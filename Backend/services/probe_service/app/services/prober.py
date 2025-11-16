"""Prober service for executing API probes."""

import hashlib
from dataclasses import dataclass
from typing import Any
from uuid import UUID, uuid4

import httpx
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from shared.models.events import ProbeMetricEvent
from shared.utils.time import utc_now

from ..clients.config_service_client import (
    MonitoredAPIBasic,
    fetch_active_monitored_apis,
)
from ..kafka.producer import send_probe_metric
from shared.utils.logging import get_logger

logger = get_logger(__name__)


@dataclass
class MonitoredAPIConfig:
    """Internal configuration for a monitored API."""

    id: UUID
    service_name: str
    endpoint: str
    environment: str
    url: str
    http_method: str
    headers: dict[str, Any] | None
    body_template: dict[str, Any] | None
    probe_interval_seconds: int
    timeout_ms: int
    domain: str
    category: str

    @classmethod
    def from_basic(cls, api: MonitoredAPIBasic) -> "MonitoredAPIConfig":
        """Create MonitoredAPIConfig from MonitoredAPIBasic."""
        return cls(
            id=api.id,
            service_name=api.service_name,
            endpoint=api.endpoint,
            environment=api.environment,
            url=api.url,
            http_method=api.http_method,
            headers=api.headers,
            body_template=api.body_template,
            probe_interval_seconds=api.probe_interval_seconds,
            timeout_ms=api.timeout_ms,
            domain=api.domain,
            category=api.category,
        )


class Prober:
    """Service for scheduling and executing API probes."""

    def __init__(self):
        """Initialize the Prober."""
        self.scheduler = AsyncIOScheduler()
        self.monitored_apis: dict[UUID, MonitoredAPIConfig] = {}
        self.http_client: httpx.AsyncClient | None = None
        self._started = False

    async def _ensure_http_client(self) -> None:
        """Ensure HTTP client is initialized."""
        if self.http_client is None:
            self.http_client = httpx.AsyncClient()

    async def _close_http_client(self) -> None:
        """Close HTTP client."""
        if self.http_client is not None:
            await self.http_client.aclose()
            self.http_client = None

    async def load_config_from_config_service(self) -> None:
        """
        Load active monitored APIs from config service.

        Raises:
            Exception: If fetching config fails
        """
        try:
            apis = await fetch_active_monitored_apis()
            self.monitored_apis = {
                api.id: MonitoredAPIConfig.from_basic(api) for api in apis
            }
            logger.info(f"Loaded {len(self.monitored_apis)} monitored APIs from config service")
        except Exception as e:
            logger.error(f"Failed to load config from config service: {e}")
            raise

    async def schedule_all_jobs(self) -> None:
        """Schedule probe jobs for all monitored APIs."""
        # Remove all existing jobs
        self.scheduler.remove_all_jobs()

        # Schedule a job for each monitored API
        for api_id, api_config in self.monitored_apis.items():
            job_id = f"probe_{api_id}"
            self.scheduler.add_job(
                self.run_single_probe,
                trigger=IntervalTrigger(seconds=api_config.probe_interval_seconds),
                args=[api_config],
                id=job_id,
                replace_existing=True,
            )
            logger.debug(
                f"Scheduled probe job for {api_config.service_name} "
                f"({api_config.endpoint}) every {api_config.probe_interval_seconds}s"
            )

        logger.info(f"Scheduled {len(self.monitored_apis)} probe jobs")

    async def run_single_probe(self, api_config: MonitoredAPIConfig) -> ProbeMetricEvent:
        """
        Execute a single probe for a monitored API.

        Args:
            api_config: Configuration for the API to probe

        Returns:
            ProbeMetricEvent containing probe results
        """
        await self._ensure_http_client()

        start_time = utc_now()
        probe_id = uuid4()

        try:
            # Prepare request
            method = api_config.http_method.upper()
            url = api_config.url
            headers = api_config.headers or {}
            json_data = api_config.body_template if method in ("POST", "PUT", "PATCH") else None
            timeout = httpx.Timeout(api_config.timeout_ms / 1000.0)

            # Execute request
            response = await self.http_client.request(
                method=method,
                url=url,
                headers=headers,
                json=json_data,
                timeout=timeout,
            )

            # Calculate latency
            end_time = utc_now()
            latency_ms = int((end_time - start_time).total_seconds() * 1000)

            # Determine success
            success = 200 <= response.status_code < 300

            # Compute payload hash (simple SHA256 of response text)
            payload_hash = None
            try:
                response_text = response.text
                if response_text:
                    payload_hash = f"sha256:{hashlib.sha256(response_text.encode()).hexdigest()}"
            except Exception:
                pass  # If we can't hash, leave it None

            # Build event
            event = ProbeMetricEvent(
                event_id=uuid4(),
                timestamp_utc=start_time,
                service_name=api_config.service_name,
                endpoint=api_config.endpoint,
                environment=api_config.environment,
                region=None,
                request_method=api_config.http_method,
                status_code=response.status_code,
                success=success,
                latency_ms=latency_ms,
                payload_hash=payload_hash,
                probe_id=probe_id,
                tags={
                    "domain": api_config.domain,
                    "category": api_config.category,
                },
            )

            # Send to Kafka
            await send_probe_metric(event)

            logger.info(
                f"Probe completed for {api_config.service_name} {api_config.endpoint}: "
                f"status={response.status_code}, latency={latency_ms}ms, success={success}"
            )

            return event

        except httpx.TimeoutException:
            end_time = utc_now()
            latency_ms = int((end_time - start_time).total_seconds() * 1000)

            event = ProbeMetricEvent(
                event_id=uuid4(),
                timestamp_utc=start_time,
                service_name=api_config.service_name,
                endpoint=api_config.endpoint,
                environment=api_config.environment,
                region=None,
                request_method=api_config.http_method,
                status_code=0,  # Timeout
                success=False,
                latency_ms=latency_ms,
                payload_hash=None,
                probe_id=probe_id,
                tags={
                    "domain": api_config.domain,
                    "category": api_config.category,
                    "error": "timeout",
                },
            )

            await send_probe_metric(event)
            logger.warning(
                f"Probe timeout for {api_config.service_name} {api_config.endpoint} "
                f"after {latency_ms}ms"
            )
            return event

        except Exception as e:
            end_time = utc_now()
            latency_ms = int((end_time - start_time).total_seconds() * 1000)

            event = ProbeMetricEvent(
                event_id=uuid4(),
                timestamp_utc=start_time,
                service_name=api_config.service_name,
                endpoint=api_config.endpoint,
                environment=api_config.environment,
                region=None,
                request_method=api_config.http_method,
                status_code=0,  # Error
                success=False,
                latency_ms=latency_ms,
                payload_hash=None,
                probe_id=probe_id,
                tags={
                    "domain": api_config.domain,
                    "category": api_config.category,
                    "error": str(e),
                },
            )

            await send_probe_metric(event)
            logger.error(
                f"Probe failed for {api_config.service_name} {api_config.endpoint}: {e}"
            )
            return event

    async def start(self) -> None:
        """
        Start the prober: load config and schedule jobs.

        Raises:
            Exception: If startup fails
        """
        if self._started:
            logger.warning("Prober already started")
            return

        await self.load_config_from_config_service()
        await self.schedule_all_jobs()
        self.scheduler.start()
        self._started = True
        logger.info("Prober started")

    async def reload_config(self) -> int:
        """
        Reload configuration from config service and reschedule jobs.

        Returns:
            Number of monitored APIs loaded

        Raises:
            Exception: If reload fails
        """
        await self.load_config_from_config_service()
        await self.schedule_all_jobs()
        count = len(self.monitored_apis)
        logger.info(f"Reloaded config: {count} monitored APIs")
        return count

    async def probe_now(self, monitored_api_id: UUID) -> ProbeMetricEvent:
        """
        Execute an immediate probe for a specific monitored API.

        Args:
            monitored_api_id: UUID of the monitored API to probe

        Returns:
            ProbeMetricEvent containing probe results

        Raises:
            ValueError: If monitored API not found
        """
        if monitored_api_id not in self.monitored_apis:
            raise ValueError(f"Monitored API with id {monitored_api_id} not found")

        api_config = self.monitored_apis[monitored_api_id]
        logger.info(f"Executing immediate probe for {api_config.service_name} {api_config.endpoint}")
        return await self.run_single_probe(api_config)

    async def stop(self) -> None:
        """Stop the prober and clean up resources."""
        if not self._started:
            return

        self.scheduler.shutdown(wait=True)
        await self._close_http_client()
        self._started = False
        logger.info("Prober stopped")

