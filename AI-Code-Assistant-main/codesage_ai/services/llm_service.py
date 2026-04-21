from __future__ import annotations

import os

import google.generativeai as genai
from google.api_core.exceptions import GoogleAPIError, NotFound
from openai import OpenAI


class LLMService:
    def __init__(self, config: dict) -> None:
        self.model = config["OPENAI_MODEL"]
        self.api_key = config["OPENAI_API_KEY"]
        self.provider = self._detect_provider(self.api_key)
        self.client = None

        if self.provider == "openai":
            self.client = OpenAI(api_key=self.api_key)
        elif self.provider == "gemini":
            genai.configure(api_key=self.api_key)

    def generate(self, instructions: str, prompt: str) -> str:
        if self.provider == "gemini":
            return self._generate_with_gemini(instructions, prompt)

        if not self.client:
            return (
                "No supported model API key configured. Add an OpenAI or Gemini API key to enable live reasoning.\n\n"
                "This fallback response confirms the orchestration layer is wired, "
                "but no model call was made."
            )

        response = self.client.responses.create(
            model=self.model,
            instructions=instructions,
            input=prompt,
        )
        return response.output_text

    def _detect_provider(self, api_key: str) -> str | None:
        if not api_key:
            return None
        if api_key.startswith("AIza"):
            return "gemini"
        if api_key.startswith("sk-"):
            return "openai"
        return None

    def _generate_with_gemini(self, instructions: str, prompt: str) -> str:
        candidate_models = [
            self.model or "models/gemini-2.5-flash",
            "models/gemini-2.5-flash",
            "models/gemini-flash-latest",
        ]
        full_prompt = f"{instructions}\n\n{prompt}"

        last_error: Exception | None = None
        for model_name in candidate_models:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(full_prompt)
                return (
                    getattr(response, "text", "") or "Gemini returned an empty response."
                )
            except NotFound as exc:
                last_error = exc
                continue
            except GoogleAPIError as exc:
                return f"Gemini API error: {exc}"

        if last_error:
            return f"Gemini model lookup failed: {last_error}"
        return "Gemini did not return a usable response."
