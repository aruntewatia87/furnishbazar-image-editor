from __future__ import annotations

from typing import Any

PROMPT_ORDER = [
    ("ROLE", "role"),
    ("PRODUCT LOCK", "product_lock"),
    ("IMAGE REQUIREMENTS", "image_requirements"),
    ("POSITIVE PROMPTS", "positive_prompts"),
    ("NEGATIVE PROMPTS", "negative_prompts"),
    ("OUTPUT FORMAT", "output_format"),
]


def _normalize_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str):
        return [line.strip() for line in value.splitlines() if line.strip()]
    return [str(value).strip()]


def normalize_prompt_sections(prompt_sections: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(prompt_sections or {})
    normalized["positive_prompts"] = _normalize_list(normalized.get("positive_prompts"))
    normalized["negative_prompts"] = _normalize_list(normalized.get("negative_prompts"))
    return normalized


def build_prompt(prompt_sections: dict[str, Any]) -> str:
    sections = normalize_prompt_sections(prompt_sections)

    final_sections: list[str] = []
    for title, key in PROMPT_ORDER:
        value = sections.get(key, "")
        if isinstance(value, list):
            body = "\n".join(f"- {item}" for item in value)
        else:
            body = str(value).strip()

        final_sections.append(f"{title}\n{body}".strip())

    return "\n\n".join(final_sections).strip()
