from __future__ import annotations

import asyncio
from typing import Awaitable, Callable
import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from core.job_store import create_job, update_job
from core.prompt_builder import build_prompt
from core.storage import build_group_from_source, ensure_in_storage, save_generated_image, to_data_url, to_public_url
from services.model_router import model_router

router = APIRouter()


class BatchGenerateRequest(BaseModel):
    model: str
    prompt_sections: dict
    images: list[str]
    image_count: int = Field(default=6, ge=1, le=12)


async def _run_batch_generation(
    payload: BatchGenerateRequest,
    progress_callback: Callable[[int, int, str], Awaitable[None]] | None = None,
) -> dict:
    prompt = build_prompt(payload.prompt_sections)
    results: list[dict] = []

    total = len(payload.images)
    for index, source_image in enumerate(payload.images, start=1):
        if progress_callback:
            await progress_callback(index, total, f"Generating product {index}/{total}...")

        reference_path = ensure_in_storage(source_image)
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
            saved_path = save_generated_image(image_base64, prefix=f"batch-{idx}", group=group)
            generated_images.append(
                {
                    "path": saved_path,
                    "url": to_public_url(saved_path),
                }
            )

        results.append(
            {
                "source_image": str(reference_path),
                "source_url": to_public_url(str(reference_path)),
                "generated": generated_images,
            }
        )

    return {
        "prompt": prompt,
        "count_products": len(payload.images),
        "count_images": len(payload.images) * payload.image_count,
        "results": results,
    }


async def _process_batch_job(job_id: str, payload_dict: dict) -> None:
    update_job(job_id, status="running", progress={"message": "Batch generation started"})
    payload = BatchGenerateRequest(**payload_dict)
    try:
        async def _update_progress(current: int, total: int, message: str) -> None:
            update_job(job_id, progress={"current": current, "total": total, "message": message})

        result = await _run_batch_generation(payload, progress_callback=_update_progress)
        update_job(
            job_id,
            status="completed",
            result=result,
            progress={
                "current": len(payload.images),
                "total": len(payload.images),
                "message": "Batch generation complete",
            },
        )
    except Exception as error:
        update_job(job_id, status="failed", error=str(error), progress={"message": "Batch generation failed"})


@router.post("/generate-batch-async")
async def generate_batch_async(payload: BatchGenerateRequest) -> dict:
    job = create_job("batch", payload.model_dump())
    asyncio.create_task(_process_batch_job(job["job_id"], payload.model_dump()))
    return {
        "job_id": job["job_id"],
        "status": job["status"],
    }


@router.post("/generate-batch")
async def generate_batch(payload: BatchGenerateRequest) -> dict:
    try:
        return await _run_batch_generation(payload)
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
