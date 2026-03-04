from __future__ import annotations

from fastapi import APIRouter

from services.model_router import model_router

router = APIRouter()


@router.get("/models")
async def get_models() -> dict[str, list[dict[str, str]]]:
    models = [
        {
            "name": model.get("name", ""),
            "provider": model.get("provider", ""),
            "api_type": model.get("api_type", ""),
        }
        for model in model_router.get_models()
    ]
    return {"models": models}
