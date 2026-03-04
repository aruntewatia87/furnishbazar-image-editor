from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BASE_DIR.parent
USAGE_DIR = ROOT_DIR / "generated" / "usage"
USAGE_FILE = USAGE_DIR / "events.jsonl"

USAGE_DIR.mkdir(parents=True, exist_ok=True)
USAGE_FILE.touch(exist_ok=True)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def log_usage_event(event: dict[str, Any]) -> None:
    payload = {
        "timestamp": _now_iso(),
        **event,
    }
    with USAGE_FILE.open("a", encoding="utf-8") as file:
        file.write(json.dumps(payload, ensure_ascii=False) + "\n")


def read_usage_events(limit: int | None = None) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    with USAGE_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    if limit is not None and limit > 0:
        return events[-limit:]
    return events


def summarize_usage(model_name: str | None = None) -> dict[str, Any]:
    events = read_usage_events()
    if model_name:
        events = [event for event in events if event.get("model_name") == model_name]

    total_calls = len(events)
    successful_calls = sum(1 for event in events if int(event.get("status_code", 0)) < 400)
    failed_calls = total_calls - successful_calls
    total_cost_usd = round(sum(float(event.get("estimated_cost_usd", 0.0)) for event in events), 6)
    total_images = sum(int(event.get("images_returned", 0)) for event in events)

    by_model: dict[str, dict[str, Any]] = {}
    for event in events:
        name = str(event.get("model_name", "unknown"))
        info = by_model.setdefault(
            name,
            {"calls": 0, "successful_calls": 0, "failed_calls": 0, "images": 0, "estimated_cost_usd": 0.0},
        )
        info["calls"] += 1
        if int(event.get("status_code", 0)) < 400:
            info["successful_calls"] += 1
        else:
            info["failed_calls"] += 1
        info["images"] += int(event.get("images_returned", 0))
        info["estimated_cost_usd"] += float(event.get("estimated_cost_usd", 0.0))

    for info in by_model.values():
        info["estimated_cost_usd"] = round(float(info["estimated_cost_usd"]), 6)

    return {
        "total_calls": total_calls,
        "successful_calls": successful_calls,
        "failed_calls": failed_calls,
        "total_images": total_images,
        "estimated_cost_usd": total_cost_usd,
        "by_model": by_model,
    }
