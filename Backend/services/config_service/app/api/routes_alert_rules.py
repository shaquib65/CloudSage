"""API routes for alert rules."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.alert_rule import (
    AlertRule,
    AlertRuleCreate,
    AlertRuleRead,
    AlertRuleUpdate,
)
from .deps import get_db

router = APIRouter(prefix="/alert-rules", tags=["alert-rules"])


@router.get("", response_model=list[AlertRuleRead])
async def list_alert_rules(
    service_name: Optional[str] = Query(None, description="Filter by service name"),
    metric_type: Optional[str] = Query(None, description="Filter by metric type"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    db: AsyncSession = Depends(get_db),
) -> list[AlertRuleRead]:
    """
    List all alert rules with optional filtering.

    Args:
        service_name: Filter by service name
        metric_type: Filter by metric type
        is_active: Filter by active status
        db: Database session

    Returns:
        List of alert rules
    """
    query = select(AlertRule)

    if service_name:
        query = query.where(AlertRule.service_name == service_name)
    if metric_type:
        query = query.where(AlertRule.metric_type == metric_type)
    if is_active is not None:
        query = query.where(AlertRule.is_active == is_active)

    result = await db.execute(query)
    rules = result.scalars().all()
    return [AlertRuleRead.model_validate(rule) for rule in rules]


@router.get("/{id}", response_model=AlertRuleRead)
async def get_alert_rule(
    id: UUID,
    db: AsyncSession = Depends(get_db),
) -> AlertRuleRead:
    """
    Get an alert rule by ID.

    Args:
        id: Alert rule UUID
        db: Database session

    Returns:
        Alert rule details

    Raises:
        HTTPException: 404 if not found
    """
    result = await db.execute(select(AlertRule).where(AlertRule.id == id))
    rule = result.scalar_one_or_none()

    if not rule:
        raise HTTPException(status_code=404, detail=f"Alert rule with id {id} not found")

    return AlertRuleRead.model_validate(rule)


@router.post("", response_model=AlertRuleRead, status_code=201)
async def create_alert_rule(
    rule_data: AlertRuleCreate,
    db: AsyncSession = Depends(get_db),
) -> AlertRuleRead:
    """
    Create a new alert rule.

    Args:
        rule_data: Alert rule creation data
        db: Database session

    Returns:
        Created alert rule
    """
    rule = AlertRule(**rule_data.model_dump())
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return AlertRuleRead.model_validate(rule)


@router.patch("/{id}", response_model=AlertRuleRead)
async def update_alert_rule(
    id: UUID,
    rule_data: AlertRuleUpdate,
    db: AsyncSession = Depends(get_db),
) -> AlertRuleRead:
    """
    Partially update an alert rule.

    Args:
        id: Alert rule UUID
        rule_data: Partial update data
        db: Database session

    Returns:
        Updated alert rule

    Raises:
        HTTPException: 404 if not found
    """
    result = await db.execute(select(AlertRule).where(AlertRule.id == id))
    rule = result.scalar_one_or_none()

    if not rule:
        raise HTTPException(status_code=404, detail=f"Alert rule with id {id} not found")

    update_data = rule_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(rule, field, value)

    await db.commit()
    await db.refresh(rule)
    return AlertRuleRead.model_validate(rule)


@router.delete("/{id}", status_code=204)
async def delete_alert_rule(
    id: UUID,
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Soft-delete an alert rule by setting is_active=False.

    Args:
        id: Alert rule UUID
        db: Database session

    Raises:
        HTTPException: 404 if not found
    """
    result = await db.execute(select(AlertRule).where(AlertRule.id == id))
    rule = result.scalar_one_or_none()

    if not rule:
        raise HTTPException(status_code=404, detail=f"Alert rule with id {id} not found")

    rule.is_active = False
    await db.commit()

