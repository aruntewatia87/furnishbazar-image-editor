from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel
import yaml

from core.config_loader import load_prompt_templates

router = APIRouter()


class SaveTemplateRequest(BaseModel):
    template_name: str
    template: dict


@router.get("/prompt-templates")
async def get_prompt_templates() -> dict:
    templates = load_prompt_templates()
    return {"templates": templates}


@router.post("/prompt-templates")
async def save_prompt_template(payload: SaveTemplateRequest) -> dict:
    templates = load_prompt_templates()
    templates[payload.template_name] = payload.template

    config_path = Path(__file__).resolve().parent.parent / "config" / "prompt_templates.yaml"
    with config_path.open("w", encoding="utf-8") as file:
        yaml.safe_dump({"templates": templates}, file, sort_keys=False, allow_unicode=True)

    return {"message": "Template saved", "template_name": payload.template_name}
