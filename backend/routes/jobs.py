from __future__ import annotations

from fastapi import APIRouter, HTTPException

from core.job_store import get_job, list_jobs

router = APIRouter()


@router.get("/jobs")
async def get_jobs() -> dict:
    return {"jobs": list_jobs()}


@router.get("/jobs/{job_id}")
async def get_job_by_id(job_id: str) -> dict:
    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
