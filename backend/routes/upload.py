from __future__ import annotations

from fastapi import APIRouter, File, UploadFile

from core.storage import save_upload, to_public_url

router = APIRouter()


@router.post("/upload")
async def upload_image(file: UploadFile = File(...)) -> dict[str, str]:
    content = await file.read()
    saved_path = save_upload(file.filename or "upload.png", content)
    return {
        "path": saved_path,
        "url": to_public_url(saved_path),
    }


@router.post("/upload/batch")
async def upload_batch(files: list[UploadFile] = File(...)) -> dict[str, list[dict[str, str]]]:
    uploaded: list[dict[str, str]] = []
    for file in files:
        content = await file.read()
        saved_path = save_upload(file.filename or "upload.png", content)
        uploaded.append(
            {
                "path": saved_path,
                "url": to_public_url(saved_path),
                "name": file.filename or "upload.png",
            }
        )
    return {"images": uploaded}
