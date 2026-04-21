from __future__ import annotations

import json


class PromptEngine:
    SYSTEM_PROMPT = (
        "You are CodeSage AI, an intelligent code assistant that reasons across "
        "multiple files, spots structural issues, and responds with practical "
        "developer guidance."
    )

    TASK_INSTRUCTIONS = {
        "generate": "Produce implementation-ready code with clear reasoning and dependency awareness.",
        "debug": "Follow a multi-step debugging workflow: detect issues, reason about causes, propose a fix, explain the fix.",
        "refactor": "Improve maintainability, readability, and performance without changing intended behavior.",
        "explain": "Teach the code clearly, including relationships across files when relevant.",
        "fix": "Find and repair syntax issues, logical bugs, and correctness problems. Return corrected code plus a short explanation.",
        "suggest": "Suggest meaningful next improvements, extensions, and follow-up ideas grounded in the current code and context.",
        "document": "Generate clear developer-facing documentation with summaries, parameters, returns, examples, and caveats.",
        "review": "Perform a practical code review prioritizing bugs, regressions, correctness, maintainability, performance, and security risks.",
        "tests": "Generate focused unit tests that cover normal behavior, edge cases, and failure cases.",
        "translate": "Translate the code into the requested target language while preserving behavior and idiomatic style.",
        "complexity": "Analyze runtime complexity, space usage, maintainability, and simplification opportunities.",
    }

    RESPONSE_CONTRACTS = {
        "generate": ["reasoning", "result", "explanation", "next_steps"],
        "debug": ["reasoning", "result", "explanation", "next_steps"],
        "refactor": ["reasoning", "result", "explanation", "next_steps"],
        "explain": ["reasoning", "result", "explanation", "next_steps"],
        "fix": ["detected_issues", "fixed_code", "explanation", "verification_notes"],
        "suggest": ["opportunities", "recommended_changes", "explanation", "next_steps"],
        "document": ["summary", "documentation", "usage_notes", "next_steps"],
        "review": ["findings", "risk_assessment", "recommended_changes", "next_steps"],
        "tests": ["test_strategy", "test_code", "coverage_notes", "next_steps"],
        "translate": ["translation_notes", "translated_code", "differences", "next_steps"],
        "complexity": ["time_complexity", "space_complexity", "maintainability", "next_steps"],
    }

    def build_prompt(
        self,
        task: str,
        user_prompt: str,
        code: str,
        language: str,
        target_language: str | None,
        context: dict,
        ast_summary: dict,
    ) -> tuple[str, str]:
        instructions = self.TASK_INSTRUCTIONS.get(
            task, self.TASK_INSTRUCTIONS["explain"]
        )
        prompt = {
            "task": task,
            "user_prompt": user_prompt,
            "language": language,
            "target_language": target_language,
            "code": code,
            "multi_file_context": context,
            "ast_analysis": ast_summary,
            "response_contract": {
                "sections": self.RESPONSE_CONTRACTS.get(
                    task, self.RESPONSE_CONTRACTS["explain"]
                ),
                "style": "concise but technically specific",
            },
        }
        return self.SYSTEM_PROMPT + " " + instructions, json.dumps(prompt, indent=2)
