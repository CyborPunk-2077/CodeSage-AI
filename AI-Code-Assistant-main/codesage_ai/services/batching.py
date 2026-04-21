from __future__ import annotations


class PromptBatcher:
    def batch(self, prompt: str, chunk_size: int = 6000) -> list[str]:
        if len(prompt) <= chunk_size:
            return [prompt]

        chunks = []
        start = 0
        while start < len(prompt):
            chunks.append(prompt[start : start + chunk_size])
            start += chunk_size
        return chunks
