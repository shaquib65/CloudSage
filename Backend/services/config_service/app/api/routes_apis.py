"""API routes for monitored APIs."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.monitored_api import (
    MonitoredAPI,
    MonitoredAPICreate,
    MonitoredAPIRead,
    MonitoredAPIUpdate,
)
from .deps import get_db

router = APIRouter(prefix="/apis", tags=["monitored-apis"])


@router.get("", response_model=list[MonitoredAPIRead])
async def list_monitored_apis(
    service_name: Optional[str] = Query(None, description="Filter by service name"),
    environment: Optional[str] = Query(None, description="Filter by environment"),
    domain: Optional[str] = Query(None, description="Filter by domain"),
    category: Optional[str] = Query(None, description="Filter by category"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    db: AsyncSession = Depends(get_db),
) -> list[MonitoredAPIRead]:
    """
    List all monitored APIs with optional filtering.

    Args:
        service_name: Filter by service name
        environment: Filter by environment
        domain: Filter by domain
        category: Filter by category
        is_active: Filter by active status
        db: Database session

    Returns:
        List of monitored APIs
    """
    query = select(MonitoredAPI)

    if service_name:
        query = query.where(MonitoredAPI.service_name == service_name)
    if environment:
        query = query.where(MonitoredAPI.environment == environment)
    if domain:
        query = query.where(MonitoredAPI.domain == domain)
    if category:
        query = query.where(MonitoredAPI.category == category)
    if is_active is not None:
        query = query.where(MonitoredAPI.is_active == is_active)

    result = await db.execute(query)
    apis = result.scalars().all()
    return [MonitoredAPIRead.model_validate(api) for api in apis]


@router.get("/{id}", response_model=MonitoredAPIRead)
async def get_monitored_api(
    id: UUID,
    db: AsyncSession = Depends(get_db),
) -> MonitoredAPIRead:
    """
    Get a monitored API by ID.

    Args:
        id: Monitored API UUID
        db: Database session

    Returns:
        Monitored API details

    Raises:
        HTTPException: 404 if not found
    """
    result = await db.execute(select(MonitoredAPI).where(MonitoredAPI.id == id))
    api = result.scalar_one_or_none()

    if not api:
        raise HTTPException(status_code=404, detail=f"Monitored API with id {id} not found")

    return MonitoredAPIRead.model_validate(api)


@router.post("", response_model=MonitoredAPIRead, status_code=201)
async def create_monitored_api(
    api_data: MonitoredAPICreate,
    db: AsyncSession = Depends(get_db),
) -> MonitoredAPIRead:
    """
    Create a new monitored API.

    Args:
        api_data: Monitored API creation data
        db: Database session

    Returns:
        Created monitored API
    """
    api = MonitoredAPI(**api_data.model_dump())
    db.add(api)
    await db.commit()
    await db.refresh(api)
    return MonitoredAPIRead.model_validate(api)


@router.patch("/{id}", response_model=MonitoredAPIRead)
async def update_monitored_api(
    id: UUID,
    api_data: MonitoredAPIUpdate,
    db: AsyncSession = Depends(get_db),
) -> MonitoredAPIRead:
    """
    Partially update a monitored API.

    Args:
        id: Monitored API UUID
        api_data: Partial update data
        db: Database session

    Returns:
        Updated monitored API

    Raises:
        HTTPException: 404 if not found
    """
    result = await db.execute(select(MonitoredAPI).where(MonitoredAPI.id == id))
    api = result.scalar_one_or_none()

    if not api:
        raise HTTPException(status_code=404, detail=f"Monitored API with id {id} not found")

    update_data = api_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(api, field, value)

    await db.commit()
    await db.refresh(api)
    return MonitoredAPIRead.model_validate(api)


@router.delete("/{id}", status_code=204)
async def delete_monitored_api(
    id: UUID,
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Soft-delete a monitored API by setting is_active=False.

    Args:
        id: Monitored API UUID
        db: Database session

    Raises:
        HTTPException: 404 if not found
    """
    result = await db.execute(select(MonitoredAPI).where(MonitoredAPI.id == id))
    api = result.scalar_one_or_none()

    if not api:
        raise HTTPException(status_code=404, detail=f"Monitored API with id {id} not found")

    api.is_active = False
    await db.commit()

