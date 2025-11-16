"""FastAPI application for CloudSage Gateway Service."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes_alerts import router as alerts_router
from .api.routes_alert_rules import router as alert_rules_router
from .api.routes_anomalies import router as anomalies_router
from .api.routes_apis import router as apis_router
from .api.routes_dashboard import router as dashboard_router
from .api.routes_health import router as health_router
from .api.routes_insights import router as insights_router
from .api.routes_metrics import router as metrics_router
from .api.routes_probe import router as probe_router
from .core.config import get_settings
from shared.db.bootstrap import init_db_schema
from shared.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()

app = FastAPI(
    title="CloudSage Gateway Service",
    version="0.1.0",
    description="Gateway service providing unified API for frontend dashboard",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize database schema on startup."""
    logger.info("Starting Gateway Service...")
    await init_db_schema()
    logger.info("DB schema ensured for Gateway Service")

# Include routers
app.include_router(health_router)
app.include_router(dashboard_router)
app.include_router(apis_router)
app.include_router(metrics_router)
app.include_router(anomalies_router)
app.include_router(alerts_router)
app.include_router(alert_rules_router)
app.include_router(insights_router)
app.include_router(probe_router)

