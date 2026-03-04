from __future__ import annotations

import os
import time
from typing import Any
from urllib.parse import urlparse

import httpx

from core.usage_tracker import log_usage_event


class NanoBananaService:
    def __init__(self, model_config: dict[str, Any]):
        self.model_config = model_config
        api_key_env = model_config.get("api_key_env", "NANO_BANANA_API_KEY")
        api_url_env = model_config.get("api_url_env", "NANO_BANANA_API_URL")

        self.api_key = os.getenv(api_key_env, "")
        self.api_url = os.getenv(api_url_env, model_config.get("default_api_url", ""))
        self.auth_mode = model_config.get(
            "auth_mode",
            "google_api_key" if model_config.get("provider") == "google" else "bearer",
        )
        self.request_format = model_config.get(
            "request_format",
            "google_generate_content" if model_config.get("provider") == "google" else "legacy_simple",
        )
        self.cost_per_api_call_usd = float(model_config.get("cost_per_api_call_usd", 0.0))
        self.cost_per_image_usd = float(model_config.get("cost_per_image_usd", 0.0))

    @staticmethod
    def _parse_data_url(image_data_url: str) -> tuple[str, str]:
        if not image_data_url.startswith("data:") or "," not in image_data_url:
            raise ValueError("reference image must be a valid data URL")

        header, data = image_data_url.split(",", maxsplit=1)
        mime_type = "image/png"
        if ";" in header:
            mime_type = header.replace("data:", "").split(";", maxsplit=1)[0] or "image/png"
        return mime_type, data

    def _build_google_generate_content_payload(self, prompt: str, image_data_url: str) -> dict[str, Any]:
        mime_type, image_data = self._parse_data_url(image_data_url)
        return {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": mime_type,
                                "data": image_data,
                            }
                        },
                    ],
                }
            ],
            "generationConfig": {
                "responseModalities": ["IMAGE", "TEXT"],
            },
        }

    @staticmethod
    def _extract_google_images(response_data: dict[str, Any]) -> list[str]:
        images: list[str] = []
        candidates = response_data.get("candidates", [])

        for candidate in candidates:
            content = candidate.get("content", {})
            for part in content.get("parts", []):
                inline_data = part.get("inlineData") or part.get("inline_data")
                if isinstance(inline_data, dict) and inline_data.get("data"):
                    images.append(str(inline_data["data"]))

        return images

    async def _post(self, payload: dict[str, Any]) -> dict[str, Any]:
        headers: dict[str, str] = {
            "Content-Type": "application/json",
        }
        params: dict[str, str] | None = None

        if self.auth_mode == "google_api_key":
            headers["x-goog-api-key"] = self.api_key
            parsed = urlparse(self.api_url)
            existing_query = parsed.query or ""
            if "key=" not in existing_query:
                params = {"key": self.api_key}
        elif self.auth_mode == "bearer":
            headers["Authorization"] = f"Bearer {self.api_key}"
        else:
            raise ValueError(f"Unsupported auth_mode for Nano Banana service: {self.auth_mode}")

        start = time.perf_counter()

        try:
            async with httpx.AsyncClient(timeout=120) as client:
                response = await client.post(self.api_url, headers=headers, params=params, json=payload)
                response.raise_for_status()
                data = response.json()

            images_returned = 0
            if self.request_format == "google_generate_content":
                images_returned = len(self._extract_google_images(data))
            elif self.request_format == "legacy_simple":
                images_returned = len(data.get("images", []) or [])

            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            estimated_cost_usd = round(self.cost_per_api_call_usd + (self.cost_per_image_usd * images_returned), 6)

            log_usage_event(
                {
                    "provider": self.model_config.get("provider", "unknown"),
                    "model_name": self.model_config.get("name", "nano_banana"),
                    "api_type": self.model_config.get("api_type", "nano_banana"),
                    "request_format": self.request_format,
                    "status_code": response.status_code,
                    "duration_ms": elapsed_ms,
                    "images_returned": images_returned,
                    "estimated_cost_usd": estimated_cost_usd,
                    "api_url": self.api_url,
                }
            )

            return data
        except httpx.HTTPStatusError as error:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            status_code = error.response.status_code if error.response is not None else 0
            log_usage_event(
                {
                    "provider": self.model_config.get("provider", "unknown"),
                    "model_name": self.model_config.get("name", "nano_banana"),
                    "api_type": self.model_config.get("api_type", "nano_banana"),
                    "request_format": self.request_format,
                    "status_code": status_code,
                    "duration_ms": elapsed_ms,
                    "images_returned": 0,
                    "estimated_cost_usd": 0.0,
                    "api_url": self.api_url,
                    "error": str(error),
                }
            )
            raise
        except httpx.HTTPError as error:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            log_usage_event(
                {
                    "provider": self.model_config.get("provider", "unknown"),
                    "model_name": self.model_config.get("name", "nano_banana"),
                    "api_type": self.model_config.get("api_type", "nano_banana"),
                    "request_format": self.request_format,
                    "status_code": 0,
                    "duration_ms": elapsed_ms,
                    "images_returned": 0,
                    "estimated_cost_usd": 0.0,
                    "api_url": self.api_url,
                    "error": str(error),
                }
            )
            raise

    async def generate_images(self, prompt: str, image_data_url: str, image_count: int = 6) -> list[str]:
        if not self.api_key:
            raise ValueError("Nano Banana API key is missing. Set environment variable configured by api_key_env.")
        if not self.api_url:
            raise ValueError("Nano Banana API URL is missing. Set environment variable configured by api_url_env.")

        if self.request_format == "google_generate_content":
            generated_images: list[str] = []
            for _ in range(image_count):
                payload = self._build_google_generate_content_payload(prompt, image_data_url)
                data = await self._post(payload)
                images = self._extract_google_images(data)
                if not images:
                    raise ValueError("Nano Banana service returned no images in generateContent response")
                generated_images.append(images[0])

            return generated_images
        if self.request_format == "legacy_simple":
            payload = {
                "prompt": prompt,
                "reference_image": image_data_url,
                "num_images": image_count,
                "size": "16:9",
            }

            data = await self._post(payload)
            images = data.get("images", [])
            if not isinstance(images, list) or not images:
                raise ValueError("Nano Banana service returned no images")

            return [str(item) for item in images]
        else:
            raise ValueError(f"Unsupported request_format for Nano Banana service: {self.request_format}")
