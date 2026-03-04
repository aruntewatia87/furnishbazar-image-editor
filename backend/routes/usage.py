from __future__ import annotations

from fastapi import APIRouter, Query

from core.usage_tracker import read_usage_events, summarize_usage

router = APIRouter()


@router.get("/usage/events")
async def get_usage_events(limit: int = Query(default=100, ge=1, le=500), model: str | None = None) -> dict:
    events = read_usage_events(limit=limit)
    if model:
        events = [event for event in events if event.get("model_name") == model]
    return {"events": events}


@router.get("/usage/summary")
async def get_usage_summary(model: str | None = None) -> dict:
    summary = summarize_usage(model_name=model)
    return summary
