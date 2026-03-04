from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent
GENERATED_DIR = ROOT_DIR / "generated"

load_dotenv(ROOT_DIR / ".env", override=False)
load_dotenv(BASE_DIR / ".env", override=False)

from routes.batch_generate import router as batch_router
from routes.generate import router as generate_router
from routes.jobs import router as jobs_router
from routes.models import router as models_router
from routes.templates import router as templates_router
from routes.upload import router as upload_router
from routes.usage import router as usage_router

GENERATED_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Furniture AI Catalog Generator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/generated", StaticFiles(directory=str(GENERATED_DIR)), name="generated")

app.include_router(upload_router)
app.include_router(generate_router)
app.include_router(batch_router)
app.include_router(jobs_router)
app.include_router(models_router)
app.include_router(templates_router)
app.include_router(usage_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
