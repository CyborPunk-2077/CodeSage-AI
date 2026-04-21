from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class ContextFile:
    path: str
    reason: str
    excerpt: str

    def to_dict(self) -> dict:
        return asdict(self)


class ContextEngine:
    def __init__(self, config: dict) -> None:
        self.base_dir = Path(config["BASE_DIR"])
        self.max_files = config["MAX_CONTEXT_FILES"]
        self.max_chars = config["MAX_CONTEXT_CHARS"]
        self.supported_extensions = config["SUPPORTED_EXTENSIONS"]
        self.ignored_directories = {
            ".git",
            ".pytest_cache",
            ".mypy_cache",
            ".venv",
            "venv",
            "node_modules",
            "__pycache__",
        }

    def build(self, current_path: str | None, code: str, language: str) -> dict:
        files = self._collect_project_files(current_path)
        excerpts: list[ContextFile] = []
        remaining = self.max_chars

        for file_path in files[: self.max_files]:
            text = self._read_excerpt(file_path, remaining)
            if not text:
                continue
            remaining -= len(text)
            excerpts.append(
                ContextFile(
                    path=str(file_path.relative_to(self.base_dir)),
                    reason=self._infer_reason(file_path, current_path, code, language),
                    excerpt=text,
                )
            )
            if remaining <= 0:
                break

        return {
            "window_strategy": "sliding-window multi-file extraction",
            "files": [item.to_dict() for item in excerpts],
        }

    def _collect_project_files(self, current_path: str | None) -> list[Path]:
        current = self.base_dir / current_path if current_path else None
        candidates = [
            path
            for path in self.base_dir.rglob("*")
            if path.is_file()
            and path.suffix in self.supported_extensions
            and not any(part in self.ignored_directories for part in path.parts)
        ]
        candidates.sort(key=lambda path: self._priority(path, current))
        return candidates

    def _priority(self, path: Path, current: Path | None) -> tuple[int, int, str]:
        is_current = int(not current or path != current)
        depth = len(path.parts)
        return (is_current, depth, str(path))

    def _read_excerpt(self, file_path: Path, remaining: int) -> str:
        try:
            content = file_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        if not content.strip():
            return ""

        if len(content) <= remaining:
            return content

        chunk_size = max(remaining, 0)
        if chunk_size <= 0:
            return ""

        lines = content.splitlines()
        window = []
        total = 0
        for line in lines:
            total += len(line) + 1
            if total > chunk_size:
                break
            window.append(line)
        return "\n".join(window)

    def _infer_reason(
        self, file_path: Path, current_path: str | None, code: str, language: str
    ) -> str:
        suffix = file_path.suffix.lower()
        if current_path and str(file_path).endswith(current_path):
            return "Primary file under analysis"
        if suffix in {".py", ".js", ".ts"} and language.lower() in suffix:
            return "Language-matched dependency hint"
        if file_path.name.lower().startswith("test"):
            return "Likely behavioral reference from tests"
        if suffix in {".html", ".css"}:
            return "Relevant UI surface"
        return "Nearby project context for cross-file reasoning"
