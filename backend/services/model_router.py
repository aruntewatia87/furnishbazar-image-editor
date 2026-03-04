from __future__ import annotations

from typing import Any

from core.config_loader import load_models_config
from services.gemini_service import GeminiService
from services.nano_banana_service import NanoBananaService


class ModelRouter:
    def __init__(self) -> None:
        self.models = load_models_config()
        self.model_map = {model["name"]: model for model in self.models if "name" in model}

    def get_models(self) -> list[dict[str, Any]]:
        return self.models

    async def generate_images(
        self,
        model_name: str,
        prompt: str,
        reference_image: str,
        image_count: int = 6,
    ) -> list[str]:
        config = self.model_map.get(model_name)
        if not config:
            raise ValueError(f"Unknown model: {model_name}")

        api_type = config.get("api_type")

        if api_type == "gemini":
            service = GeminiService(config)
        elif api_type == "nano_banana":
            service = NanoBananaService(config)
        else:
            raise ValueError(f"Unsupported model api_type: {api_type}")

        return await service.generate_images(prompt=prompt, image_data_url=reference_image, image_count=image_count)


model_router = ModelRouter()
