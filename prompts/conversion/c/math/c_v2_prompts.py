#!/usr/bin/env python3
"""
C-v2 prompts for math Concept Reduction.

Prompts are stored in the `prompts/` directory as plain text files so that
prompt engineering can be done without touching Python code.  This module
reads those files and injects the canonical example, case lessons, and
problem-specific placeholders.

This module intentionally does not reuse the old C schema
(`concept_tags`, `key_values`, `formula`, `target`) as the representation
itself.  The solver-facing representation is always the `text` field for each
level.  Audit fields are allowed but optional.
"""

from __future__ import annotations

import os
from pathlib import Path


_PROMPTS_VERSION = os.environ.get("PROMPTS_VERSION", "")
if _PROMPTS_VERSION:
    PROMPTS_DIR = Path(__file__).resolve().parent / f"prompts_{_PROMPTS_VERSION}"
else:
    PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"


C_V2_SYSTEM_PROMPT = """You are a math representation expert for Concept Reduction v2.

Your job is to preserve the exact mathematical problem while changing only the
representation layer. You must never solve the problem unless the requested
representation level explicitly requires an executable expression whose return
value is the target expression.

Core legality constraints:
1. Preserve all mathematical facts, numerical values, units, sets, domains, and constraints.
2. Preserve the exact target quantity and answer interface.
3. Do not leak a ground-truth answer that is not already stated in the problem.
4. Do not add assumptions, feasibility constraints, approximations, or rounding rules.
5. Pay special attention to percentage bases, units, geometry anchors, probability cases, and symbolic target direction.
"""


C_V2_CANONICAL_EXAMPLE = """Canonical example:

Original problem:
Alice has 10 yuan. Bob has 3 times as much money as Alice. Find their total amount.

Level 1:
Alice has 10 yuan.
Bob's amount is 3 times Alice's amount.
Question: compute the total amount of Alice and Bob.

Level 2:
Let A be Alice's amount and B be Bob's amount.
Given: A = 10.
Relation: B = 3*A.
Target: find S = A + B.

Level 3:
A = 10; B = 3*A; S = A + B; return S
"""


C_V2_MATH_CASE_LESSONS = """Case-informed rules from the old C pilot:

Positive rules:
- For probability, enumerate all favorable cases that satisfy the condition. If an even sum can come from both-even or both-odd, keep both cases.
- For algebraic equivalence, keep the target direction explicit. "How many treeks equal one squig" means return k where S = k*T, not T/S.
- For geometry, keep incidence and base-height anchors explicit. The area of triangle ACD may require AD and CD; do not use AC as a base unless its corresponding height is known.
- For ratios, percentages, discounts, and remainders, preserve the base quantity and the meaning of the remainder.

Forbidden rules:
- Do not replace a target expression with its reciprocal.
- Do not let Level 3 become only a list of equations without a final target binding.
- Do not simplify away a geometric construction point, foot of altitude, angle condition, or domain restriction.
- Do not rewrite a probability condition into only one favorable case when multiple cases exist.
"""


def _load_prompt_template(level: str) -> str:
    path = PROMPTS_DIR / f"{level}.txt"
    if not path.is_file():
        raise FileNotFoundError(f"Missing prompt file: {path}")
    return path.read_text(encoding="utf-8")


def build_l1_prompt(problem_text: str) -> str:
    return _load_prompt_template("l1").format(
        problem_text=problem_text,
        canonical_example=C_V2_CANONICAL_EXAMPLE,
        case_lessons=C_V2_MATH_CASE_LESSONS,
    )


def build_l2_prompt(problem_text: str, l1_text: str, dataset: str = "") -> str:
    # Use a math-specific L2 prompt for MATH benchmark problems to reduce format variance.
    template_name = "l2_math" if "MATH" in dataset.upper() else "l2"
    return _load_prompt_template(template_name).format(
        problem_text=problem_text,
        l1_text=l1_text,
        canonical_example=C_V2_CANONICAL_EXAMPLE,
        case_lessons=C_V2_MATH_CASE_LESSONS,
    )


def build_l3_prompt(original_text: str, l1_text: str, l2_text: str) -> str:
    return _load_prompt_template("l3").format(
        original_text=original_text,
        l1_text=l1_text,
        l2_text=l2_text,
        canonical_example=C_V2_CANONICAL_EXAMPLE,
        case_lessons=C_V2_MATH_CASE_LESSONS,
    )
