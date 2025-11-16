"""Pydantic event models for Kafka message serialization."""

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, field_validator


class Severity(str, Enum):
    """Anomaly and alert severity levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ProbeMetricEvent(BaseModel):
    """Represents one probe result from the Probe Service."""

    event_id: UUID = Field(default_factory=uuid4, description="Unique UUID for the metric event")
    timestamp_utc: datetime = Field(description="Timestamp in UTC")
    service_name: str = Field(description="Service name, e.g., 'checkout-api'")
    endpoint: str = Field(description="Endpoint path, e.g., 'POST /orders'")
    environment: str = Field(description="Environment, e.g., 'prod', 'staging'")
    region: str | None = Field(default=None, description="Region identifier")
    request_method: str = Field(description="HTTP method, e.g., 'GET', 'POST'")
    status_code: int = Field(description="HTTP status code")
    success: bool = Field(description="Whether the request was successful")
    latency_ms: int = Field(description="Request latency in milliseconds")
    payload_hash: str | None = Field(
        default=None, description="Hash of response payload, e.g., 'sha256:abcd...'"
    )
    probe_id: UUID | None = Field(default=None, description="UUID of the probe job that produced this")
    tags: dict[str, Any] = Field(default_factory=dict, description="Arbitrary metadata tags")

    @field_validator("request_method")
    @classmethod
    def validate_method(cls, v: str) -> str:
        """Validate HTTP method."""
        valid_methods = {"GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"}
        if v.upper() not in valid_methods:
            raise ValueError(f"Invalid HTTP method: {v}")
        return v.upper()

    class Config:
        """Pydantic config."""

        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v),
        }
        json_schema_extra = {
            "example": {
                "event_id": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp_utc": "2024-01-15T10:30:00Z",
                "service_name": "checkout-api",
                "endpoint": "POST /orders",
                "environment": "prod",
                "region": "us-east-1",
                "request_method": "POST",
                "status_code": 200,
                "success": True,
                "latency_ms": 245,
                "payload_hash": "sha256:abcd1234...",
                "probe_id": "123e4567-e89b-12d3-a456-426614174001",
                "tags": {"domain": "ecommerce", "category": "payment"},
            }
        }


class AnomalyEvent(BaseModel):
    """Represents a detected anomaly in metrics."""

    anomaly_id: UUID = Field(default_factory=uuid4, description="Unique UUID for the anomaly")
    detected_at_utc: datetime = Field(description="When the anomaly was detected")
    window_start_utc: datetime = Field(description="Start of the time window analyzed")
    window_end_utc: datetime = Field(description="End of the time window analyzed")
    service_name: str = Field(description="Service name where anomaly was detected")
    endpoint: str = Field(description="Endpoint where anomaly was detected")
    environment: str = Field(description="Environment, e.g., 'prod', 'staging'")
    metric_type: str = Field(description="Type of metric, e.g., 'latency', 'error_rate', 'timeout_rate'")
    observed_value: float = Field(description="The observed metric value")
    expected_value: float = Field(description="The expected/baseline metric value")
    units: str = Field(description="Units of the metric, e.g., 'ms', 'fraction'")
    anomaly_score: float = Field(description="Anomaly score, e.g., z-score or model score")
    severity: Severity = Field(description="Severity level of the anomaly")
    algorithm: str = Field(description="Algorithm used, e.g., 'zscore_moving_window', 'isolation_forest'")
    supporting_stats: dict[str, Any] = Field(
        default_factory=dict,
        description="Supporting statistics, e.g., mean, std_dev, sample_size, percentile_95",
    )
    tags: dict[str, Any] = Field(default_factory=dict, description="Arbitrary metadata tags")

    class Config:
        """Pydantic config."""

        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v),
        }
        json_schema_extra = {
            "example": {
                "anomaly_id": "123e4567-e89b-12d3-a456-426614174002",
                "detected_at_utc": "2024-01-15T10:35:00Z",
                "window_start_utc": "2024-01-15T10:30:00Z",
                "window_end_utc": "2024-01-15T10:35:00Z",
                "service_name": "checkout-api",
                "endpoint": "POST /orders",
                "environment": "prod",
                "metric_type": "latency",
                "observed_value": 1250.5,
                "expected_value": 245.0,
                "units": "ms",
                "anomaly_score": 4.2,
                "severity": "high",
                "algorithm": "zscore_moving_window",
                "supporting_stats": {
                    "mean": 245.0,
                    "std_dev": 50.0,
                    "sample_size": 1000,
                    "percentile_95": 350.0,
                },
                "tags": {"domain": "ecommerce"},
            }
        }


class AlertEvent(BaseModel):
    """Represents an alert emitted after an anomaly."""

    alert_id: UUID = Field(default_factory=uuid4, description="Unique UUID for the alert")
    anomaly_id: UUID = Field(description="UUID of the associated anomaly")
    created_at_utc: datetime = Field(description="When the alert was created")
    severity: Severity = Field(description="Severity level of the alert")
    channel: list[str] = Field(description="Channels used, e.g., ['slack', 'email']")
    status: str = Field(description="Alert status, e.g., 'sent', 'failed', 'throttled'")
    title: str = Field(description="Alert title")
    short_message: str = Field(description="Short alert message")
    details_url: str | None = Field(default=None, description="Link to dashboard entry")
    targets: dict[str, Any] = Field(
        default_factory=dict, description="Target information, e.g., Slack channel, email recipients"
    )

    class Config:
        """Pydantic config."""

        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v),
        }
        json_schema_extra = {
            "example": {
                "alert_id": "123e4567-e89b-12d3-a456-426614174003",
                "anomaly_id": "123e4567-e89b-12d3-a456-426614174002",
                "created_at_utc": "2024-01-15T10:35:05Z",
                "severity": "high",
                "channel": ["slack", "email"],
                "status": "sent",
                "title": "High Latency Anomaly Detected",
                "short_message": "Checkout API latency increased 410%",
                "details_url": "https://dashboard.cloudsage.io/anomalies/123e4567...",
                "targets": {"slack_channel": "#alerts", "email": ["team@example.com"]},
            }
        }


class InsightRecord(BaseModel):
    """Represents LLM-generated explanation for an anomaly."""

    insight_id: UUID = Field(default_factory=uuid4, description="Unique UUID for the insight")
    anomaly_id: UUID = Field(description="UUID of the associated anomaly")
    generated_at_utc: datetime = Field(description="When the insight was generated")
    summary: str = Field(description="Short natural-language summary")
    root_cause_hypothesis: list[str] = Field(
        default_factory=list, description="List of potential root causes"
    )
    recommended_actions: list[str] = Field(
        default_factory=list, description="List of recommended actions"
    )
    llm_model: str = Field(description="LLM model used, e.g., 'gemini-1.5-flash'")
    prompt_version: str = Field(description="Version of the prompt template, e.g., 'v1'")
    raw_context: dict[str, Any] = Field(
        default_factory=dict, description="Raw numeric/structured context passed to the LLM"
    )

    class Config:
        """Pydantic config."""

        json_encoders = {
            datetime: lambda v: v.isoformat(),
            UUID: lambda v: str(v),
        }
        json_schema_extra = {
            "example": {
                "insight_id": "123e4567-e89b-12d3-a456-426614174004",
                "anomaly_id": "123e4567-e89b-12d3-a456-426614174002",
                "generated_at_utc": "2024-01-15T10:35:10Z",
                "summary": "Payment API failures increased 62% during sale hours due to gateway timeout",
                "root_cause_hypothesis": [
                    "Payment gateway experiencing high load",
                    "Network connectivity issues",
                    "Database connection pool exhaustion",
                ],
                "recommended_actions": [
                    "Scale up payment gateway instances",
                    "Check network latency to payment provider",
                    "Review database connection pool settings",
                ],
                "llm_model": "gemini-1.5-flash",
                "prompt_version": "v1",
                "raw_context": {
                    "anomaly_score": 4.2,
                    "observed_value": 1250.5,
                    "expected_value": 245.0,
                    "metric_type": "latency",
                },
            }
        }

