#!/usr/bin/env python3
"""Logic v1 prompts with optional task-specific guidance and few-shot examples."""

from __future__ import annotations

import re
from pathlib import Path


THIS_DIR = Path(__file__).resolve().parent
PROMPTS_DIR = THIS_DIR / "prompts_logic"
TASK_GUIDES_DIR = PROMPTS_DIR / "task_guides"
EXAMPLES_DIR = PROMPTS_DIR / "examples"


LOGIC_V1_SYSTEM_PROMPT = """You are a logic/reasoning representation expert for Concept Reduction v1.

Your job is to preserve the exact logical problem while changing only the representation layer. You must never solve the problem unless the requested representation level explicitly requires an executable expression whose return value is the target answer.

Core legality constraints:
1. Preserve all facts, premises, rules, constraints, entities, and relations.
2. Preserve the exact target question and answer interface.
3. Do not leak a ground-truth answer that is not already stated in the problem.
4. Do not add assumptions, feasibility constraints, or reasoning shortcuts not in the problem.
5. Pay special attention to negations, conditionals, quantifiers, ordering, and answer format.
"""


def _load_prompt_template(level: str) -> str:
    path = PROMPTS_DIR / f"{level}.txt"
    if not path.is_file():
        raise FileNotFoundError(f"Missing prompt file: {path}")
    return path.read_text(encoding="utf-8")


def _load_task_guide(level: str, task_name: str) -> str:
    """Load optional task-specific guidance for a level.

    First try an exact match, then fall back to the longest matching prefix.
    This lets guides like `logical_deduction_l2.txt` apply to
    `logical_deduction_seven_objects` as well.
    """
    if not task_name:
        return ""
    safe_name = task_name.replace("/", "_").replace("\\", "_")
    candidates = [TASK_GUIDES_DIR / f"{safe_name}_{level}.txt"]
    # Prefix fallback: find the longest guide filename that is a prefix of task_name.
    prefix_matches = sorted(
        (p for p in TASK_GUIDES_DIR.glob(f"*_{level}.txt")
         if safe_name.startswith(p.stem.rsplit(f"_{level}", 1)[0])),
        key=lambda p: len(p.stem.rsplit(f"_{level}", 1)[0]),
        reverse=True,
    )
    candidates.extend(prefix_matches)
    for path in candidates:
        if path.is_file():
            return "\n\n" + path.read_text(encoding="utf-8")
    return ""


def _load_example(level: str, task_name: str) -> str:
    """Load a few-shot example for a task if one exists.

    Examples are stored as single files under prompts_logic/examples/.
    Each file contains sections marked with === Level N ===.
    """
    if not task_name:
        return ""
    safe_name = task_name.replace("/", "_").replace("\\", "_")
    # Try exact task name, then prefix match.
    candidates = [EXAMPLES_DIR / f"{safe_name}.txt"]
    prefix_matches = sorted(
        (p for p in EXAMPLES_DIR.glob("*.txt")
         if safe_name.startswith(p.stem)),
        key=lambda p: len(p.stem),
        reverse=True,
    )
    candidates.extend(prefix_matches)
    for path in candidates:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        # Find section for this level, e.g. "=== Level 1 ==="
        pattern = rf"===\s*Level\s*{level}\s*===(.+?)(?:===\s*Level\s*\d+\s*===|$)"
        m = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if m:
            return "\n\n=== EXAMPLE FOR THIS TASK ===\n" + m.group(1).strip()
    return ""


def _maybe_append_guide(base_prompt: str, level: str, task_name: str) -> str:
    guide = _load_task_guide(level, task_name)
    example = _load_example(level, task_name)
    extra = (guide + example).strip()
    if not extra:
        return base_prompt
    # Insert the guide/example just before the JSON output block.
    marker = "Return ONLY a JSON object with a single `text` field:"
    if marker in base_prompt:
        head, sep, tail = base_prompt.rpartition(marker)
        return head + "\n\n" + extra + "\n\n" + sep + tail
    return base_prompt + "\n\n" + extra


def build_l1_prompt(problem_text: str, task_name: str = "") -> str:
    base = _load_prompt_template("l1").format(problem_text=problem_text)
    return _maybe_append_guide(base, "1", task_name)


def build_l2_prompt(problem_text: str, l1_text: str, task_name: str = "") -> str:
    base = _load_prompt_template("l2").format(
        problem_text=problem_text,
        l1_text=l1_text,
    )
    return _maybe_append_guide(base, "2", task_name)


def build_l3_prompt(original_text: str, l1_text: str, l2_text: str, task_name: str = "") -> str:
    base = _load_prompt_template("l3").format(
        original_text=original_text,
        l1_text=l1_text,
        l2_text=l2_text,
    )
    return _maybe_append_guide(base, "3", task_name)
