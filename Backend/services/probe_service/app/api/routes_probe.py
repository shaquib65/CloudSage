"""API routes for probe service."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from shared.models.events import ProbeMetricEvent

from ..services.prober import Prober
from .deps import ProbeNowRequest, get_logger_dep, get_prober_dep, get_settings_dep

router = APIRouter(prefix="/probe", tags=["probe"])


@router.post("/reload-config")
async def reload_config(
    prober: Prober = Depends(get_prober_dep),
    logger=Depends(get_logger_dep),
) -> dict[str, str | int]:
    """
    Reload monitored APIs configuration from config service.

    Returns:
        Status message with count of loaded APIs
    """
    try:
        count = await prober.reload_config()
        logger.info(f"Config reloaded: {count} monitored APIs")
        return {"status": "reloaded", "count": count}
    except Exception as e:
        logger.error(f"Failed to reload config: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to reload config: {str(e)}")


@router.post("/now", response_model=ProbeMetricEvent)
async def probe_now(
    request: ProbeNowRequest,
    prober: Prober = Depends(get_prober_dep),
    logger=Depends(get_logger_dep),
) -> ProbeMetricEvent:
    """
    Execute an immediate probe for a specific monitored API.

    Args:
        request: Request containing monitored_api_id

    Returns:
        ProbeMetricEvent containing probe results

    Raises:
        HTTPException: 404 if API not found, 500 on probe failure
    """
    try:
        event = await prober.probe_now(request.monitored_api_id)
        logger.info(f"Immediate probe completed for {request.monitored_api_id}")
        return event
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to execute immediate probe: {e}")
        raise HTTPException(status_code=500, detail=f"Probe failed: {str(e)}")

