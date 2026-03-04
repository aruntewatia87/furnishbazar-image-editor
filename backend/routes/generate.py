from __future__ import annotations

import asyncio
import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from core.job_store import create_job, update_job
from core.prompt_builder import build_prompt
from core.storage import build_group_from_source, ensure_in_storage, save_generated_image, to_data_url, to_public_url
from services.model_router import model_router

router = APIRouter()


class GenerateRequest(BaseModel):
    model: str
    prompt_sections: dict
    image_path: str
    image_count: int = Field(default=6, ge=1, le=12)


async def _run_single_generation(payload: GenerateRequest) -> dict:
    reference_path = ensure_in_storage(payload.image_path)
    prompt = build_prompt(payload.prompt_sections)
    reference_data_url = to_data_url(str(reference_path))

    images_base64 = await model_router.generate_images(
        model_name=payload.model,
        prompt=prompt,
        reference_image=reference_data_url,
        image_count=payload.image_count,
    )

    generated_images: list[dict[str, str]] = []
    group = build_group_from_source(str(reference_path))
    for idx, image_base64 in enumerate(images_base64, start=1):
        saved_path = save_generated_image(image_base64, prefix=f"{payload.model}-{idx}", group=group)
        generated_images.append(
            {
                "path": saved_path,
                "url": to_public_url(saved_path),
            }
        )

    return {
        "prompt": prompt,
        "images": generated_images,
    }


async def _process_single_job(job_id: str, payload_dict: dict) -> None:
    update_job(job_id, status="running", progress={"message": "Generation started"})
    payload = GenerateRequest(**payload_dict)
    try:
        update_job(job_id, progress={"current": 1, "total": 1, "message": "Generating images..."})
        result = await _run_single_generation(payload)
        update_job(
            job_id,
            status="completed",
            result=result,
            progress={"current": 1, "total": 1, "message": "Generation complete"},
        )
    except Exception as error:
        update_job(job_id, status="failed", error=str(error), progress={"message": "Generation failed"})


@router.post("/generate-async")
async def generate_images_async(payload: GenerateRequest) -> dict:
    job = create_job("single", payload.model_dump())
    asyncio.create_task(_process_single_job(job["job_id"], payload.model_dump()))
    return {
        "job_id": job["job_id"],
        "status": job["status"],
    }


@router.post("/generate")
async def generate_images(payload: GenerateRequest) -> dict:
    try:
        return await _run_single_generation(payload)
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except httpx.HTTPStatusError as error:
        provider_response = error.response.text
        raise HTTPException(
            status_code=502,
            detail=f"Upstream model API error: {provider_response}",
        ) from error
    except httpx.HTTPError as error:
        raise HTTPException(status_code=502, detail=f"Model API request failed: {error}") from error
