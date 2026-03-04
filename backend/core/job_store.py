from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
import uuid


JOBS: dict[str, dict[str, Any]] = {}


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_job(job_type: str, payload: dict[str, Any]) -> dict[str, Any]:
    job_id = uuid.uuid4().hex
    job = {
        "job_id": job_id,
        "job_type": job_type,
        "status": "queued",
        "payload": payload,
        "progress": {
            "current": 0,
            "total": 0,
            "message": "Queued",
        },
        "result": None,
        "error": None,
        "created_at": _now_iso(),
        "updated_at": _now_iso(),
    }
    JOBS[job_id] = job
    return job


def update_job(job_id: str, **kwargs: Any) -> dict[str, Any] | None:
    job = JOBS.get(job_id)
    if not job:
        return None

    for key, value in kwargs.items():
        if key == "progress" and isinstance(value, dict):
            job["progress"] = {**job.get("progress", {}), **value}
        else:
            job[key] = value

    job["updated_at"] = _now_iso()
    return job


def get_job(job_id: str) -> dict[str, Any] | None:
    return JOBS.get(job_id)


def list_jobs() -> list[dict[str, Any]]:
    return sorted(JOBS.values(), key=lambda item: item["created_at"], reverse=True)
