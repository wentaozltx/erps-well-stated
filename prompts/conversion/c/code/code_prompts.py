#!/usr/bin/env python3
"""Prompt builder for code Concept Reduction."""

from __future__ import annotations

from pathlib import Path


THIS_DIR = Path(__file__).resolve().parent
PROMPTS_DIR = THIS_DIR / "prompts"


CODE_SYSTEM_PROMPT = """You are a code representation expert for Concept Reduction.

Your job is to preserve the exact programming problem while changing only the representation layer. You must never solve the problem unless the requested representation level explicitly asks for code.

Core legality constraints:
1. Preserve the function name, signature, and parameter names.
2. Preserve all input/output types, constraints, and edge cases.
3. Do not leak the canonical solution or ground-truth implementation.
4. Do not add assumptions not stated in the problem.
"""


def _load(level: str) -> str:
    path = PROMPTS_DIR / f"{level}.txt"
    if not path.is_file():
        raise FileNotFoundError(f"Missing prompt file: {path}")
    return path.read_text(encoding="utf-8")


def build_l1_prompt(problem_text: str, function_name: str = "") -> str:
    return _load("l1").format(
        problem_text=problem_text,
        function_name=function_name,
    )


def build_l2_prompt(problem_text: str, l1_text: str, function_name: str = "") -> str:
    return _load("l2").format(
        problem_text=problem_text,
        l1_text=l1_text,
        function_name=function_name,
    )


def build_l3_prompt(problem_text: str, l1_text: str, l2_text: str, function_name: str = "") -> str:
    return _load("l3").format(
        problem_text=problem_text,
        l1_text=l1_text,
        l2_text=l2_text,
        function_name=function_name,
    )


def build_solver_prompt(problem_text: str, entry_point: str = "") -> str:
    hint = f"Function name: {entry_point}" if entry_point else ""
    return f"""Please solve the following programming problem. Write a complete, correct Python function.

{hint}

{problem_text}

Your solution should be a self-contained Python code snippet with the required function definition.
Do not include test cases, example usage, or explanations outside the code.

Solution:
"""
