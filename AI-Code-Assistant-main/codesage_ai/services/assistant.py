from __future__ import annotations

import hashlib
from time import perf_counter

from .ast_analysis import ASTAnalyzer
from .batching import PromptBatcher
from .cache import ResultCache
from .context_engine import ContextEngine
from .llm_service import LLMService
from .prompt_engine import PromptEngine


class CodeSageAssistant:
    SUPPORTED_TASKS = {
        "generate",
        "debug",
        "refactor",
        "explain",
        "fix",
        "suggest",
        "document",
        "review",
        "tests",
        "translate",
        "complexity",
    }

    def __init__(self, config: dict) -> None:
        self.context_engine = ContextEngine(config)
        self.ast_analyzer = ASTAnalyzer()
        self.prompt_engine = PromptEngine()
        self.prompt_batcher = PromptBatcher()
        self.llm_service = LLMService(config)
        self.cache = ResultCache(
            maxsize=config["CACHE_MAX_ENTRIES"],
            ttl_seconds=config["CACHE_TTL_SECONDS"],
        )

    def handle_request(self, payload: dict) -> dict:
        task = payload.get("task", "explain")
        prompt = payload.get("prompt", "").strip()
        code = payload.get("code", "").strip()
        language = payload.get("language", "text").strip() or "text"
        target_language = payload.get("target_language", "").strip() or None
        current_path = payload.get("path")

        if task not in self.SUPPORTED_TASKS:
            return {
                "status_code": 400,
                "error": f"Unsupported task '{task}'.",
            }

        if task == "translate" and not target_language:
            return {
                "status_code": 400,
                "error": "Provide target_language for translation requests.",
            }

        if not prompt and not code:
            return {
                "status_code": 400,
                "error": "Provide either a prompt or code to analyze.",
            }

        cache_key = self._cache_key(
            task, prompt, code, language, current_path, target_language
        )
        cached = self.cache.get(cache_key)
        if cached:
            cached["cache"] = "hit"
            return cached

        started = perf_counter()
        context = self.context_engine.build(
            current_path=current_path,
            code=code,
            language=language,
        )
        ast_summary = self.ast_analyzer.analyze(code, language)
        instructions, orchestrated_prompt = self.prompt_engine.build_prompt(
            task=task,
            user_prompt=prompt,
            code=code,
            language=language,
            target_language=target_language,
            context=context,
            ast_summary=ast_summary,
        )
        batches = self.prompt_batcher.batch(orchestrated_prompt)
        answer = self.llm_service.generate(instructions, "\n\n".join(batches))
        elapsed_ms = round((perf_counter() - started) * 1000, 2)

        response = {
            "status_code": 200,
            "task": task,
            "target_language": target_language,
            "cache": "miss",
            "latency_ms": elapsed_ms,
            "architecture": {
                "preprocessing": "context extraction + AST analysis",
                "inference": "task-specific prompt orchestration + batched OpenAI Responses API calls",
                "response_handling": "structured JSON envelope for async UI rendering",
            },
            "analysis": {
                "context": context,
                "ast": ast_summary,
                "batch_count": len(batches),
            },
            "answer": answer,
        }
        self.cache.set(cache_key, response.copy())
        return response

    def _cache_key(
        self,
        task: str,
        prompt: str,
        code: str,
        language: str,
        current_path: str | None,
        target_language: str | None,
    ) -> str:
        raw = "||".join(
            [task, prompt, code, language, current_path or "", target_language or ""]
        )
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()
