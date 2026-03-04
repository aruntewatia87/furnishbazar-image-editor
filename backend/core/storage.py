from __future__ import annotations

import base64
import uuid
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent
GENERATED_DIR = ROOT_DIR / "generated"
UPLOADED_DIR = GENERATED_DIR / "uploaded"
OUTPUTS_DIR = GENERATED_DIR / "outputs"

GENERATED_DIR.mkdir(parents=True, exist_ok=True)
UPLOADED_DIR.mkdir(parents=True, exist_ok=True)
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)


def save_upload(filename: str, content: bytes) -> str:
    ext = Path(filename).suffix or ".png"
    saved_name = f"{uuid.uuid4().hex}{ext}"
    path = UPLOADED_DIR / saved_name
    path.write_bytes(content)
    return str(path)


def save_generated_image(image_base64: str, prefix: str = "generated", group: str = "default") -> str:
    safe_prefix = "".join(c for c in prefix if c.isalnum() or c in ("-", "_")) or "generated"
    safe_group = "".join(c for c in group if c.isalnum() or c in ("-", "_")) or "default"
    group_dir = OUTPUTS_DIR / safe_group
    group_dir.mkdir(parents=True, exist_ok=True)
    file_path = group_dir / f"{safe_prefix}-{uuid.uuid4().hex}.png"
    file_path.write_bytes(base64.b64decode(image_base64))
    return str(file_path)


def to_data_url(image_path: str) -> str:
    path = Path(image_path)
    encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
    return f"data:image/{path.suffix.replace('.', '') or 'png'};base64,{encoded}"


def ensure_in_storage(path_str: str) -> Path:
    path = Path(path_str).resolve()
    try:
        path.relative_to(GENERATED_DIR.resolve())
    except ValueError as error:
        raise ValueError("Image path must be inside generated/") from error

    if not path.exists():
        raise FileNotFoundError(f"Image path does not exist: {path}")
    return path


def to_public_url(path_str: str) -> str:
    path = Path(path_str).resolve()
    try:
        relative = path.relative_to(GENERATED_DIR.resolve())
        return f"/generated/{relative.as_posix()}"
    except ValueError as error:
        raise ValueError("Path is not inside a public storage directory") from error


def build_group_from_source(source_image_path: str) -> str:
    source_name = Path(source_image_path).stem
    return "".join(c for c in source_name if c.isalnum() or c in ("-", "_")) or "product"
