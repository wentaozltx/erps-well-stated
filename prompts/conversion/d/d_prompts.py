"""D-Challenge 三域 decomposition prompt 模板 + dataset guidance 注入。"""

from __future__ import annotations

from typing import Any, Dict, Tuple

from bbh_task import get_bbh_task

# ── Dataset-specific guidance blocks ─────────────────────────────

DATASET_GUIDANCE: Dict[str, str] = {
    "GSM8K": """
GSM8K GUIDANCE:
- Anchor restart states explicitly (e.g., "before losing 5", "when he turns around").
- Each sub-question should ask for ONE intermediate quantity.
- Preserve all story numbers exactly; do not round or simplify.
""",
    "GSM-HARD": """
GSM-HARD GUIDANCE:
- Large numbers MUST appear exactly as in the original (commas optional).
- Break multi-step comparisons into explicit intermediate counts.
- Ask "how many at the comparison moment?" before final comparison questions.
- End with the original target quantity verbatim.
""",
    "MATH500": """
MATH500 GUIDANCE:
- Do NOT force a solving method (calculus, coordinates, enumeration).
- For geometry: ask about invariants (center, radius, symmetry) not coordinate-by-coordinate.
- For piecewise/hidden constraints: ask boundary values first.
- Preserve answer interface: degrees as 30^\\circ, bases as subscripts, symbolic forms exact.
- Keep decomposition minimal — avoid over-splitting formal proofs.
""",
    "LogiQA": """
LOGIQA GUIDANCE:
- Reproduce the FULL passage and ALL four options (A)-(D) before sub-questions.
- Sub-questions: identify core claim → what counts as support/contradiction → match option.
- Do NOT drop or rephrase options.
""",
    "BBH": """
BBH GUIDANCE (general):
- Reproduce ALL premises, constraints, and answer options exactly.
- For deduction tasks: sequential elimination sub-questions.
- For valid/invalid or yes/no: preserve the exact answer format instruction.
- Do NOT leak the correct answer.
""",
    "HumanEval": """
HUMANEVAL GUIDANCE:
- Preserve function signature and docstring requirements exactly.
- Plan only: I/O contract → edge cases → algorithm → implement reminder.
- Do NOT write code in transformed_text.
""",
    "MBPP-sanitized": """
MBPP GUIDANCE:
- Preserve function name and expected behavior from the prompt.
- Ask about return type, edge cases (empty input, ties), then algorithm plan.
- Do NOT write code in transformed_text.
""",
    "MBPP-full": """
MBPP GUIDANCE:
- Preserve function name and expected behavior from the prompt.
- Ask about return type, edge cases (empty input, ties), then algorithm plan.
- Do NOT write code in transformed_text.
""",
}

BBH_SUBTASK_GUIDANCE: Dict[str, str] = {
    "logical_deduction_five_objects": """
BBH logical_deduction GUIDANCE:
- List all ordering constraints, then ask elimination questions one golfer/position at a time.
- Preserve all answer options (A)-(E) or (A)-(G) exactly.
""",
    "logical_deduction_seven_objects": """
BBH logical_deduction GUIDANCE:
- Seven-position ordering: reproduce constraints, then sequential elimination.
""",
    "logical_deduction_three_objects": """
BBH logical_deduction GUIDANCE:
- Three-position ordering: reproduce constraints, then sequential elimination.
""",
    "dyck_languages": """
BBH dyck_languages GUIDANCE:
- Keep bracket sequence intact; ask about stack state at key positions.
""",
    "boolean_expressions": """
BBH boolean_expressions GUIDANCE:
- Keep the boolean expression intact; add minimal parsing steps only if helpful.
""",
    "formal_fallacies": """
BBH formal_fallacies GUIDANCE:
- Reproduce argument structure; ask whether conclusion follows from premises.
- Prefer minimal decomposition — do not over-explain logical terminology.
""",
    "causal_judgement": """
BBH causal_judgement GUIDANCE:
- Reproduce scenario; ask what would establish/disconfirm causation before final yes/no.
""",
    "disambiguation_qa": """
BBH disambiguation_qa GUIDANCE:
- Reproduce sentence and options; ask which interpretation each option refers to.
""",
}

# ── Base domain prompts ──────────────────────────────────────────

MATH_FEWSHOT_V05 = """You are decomposing math word problems into numbered sub-questions (aligned with n200 ERPS decomposition).

CRITICAL RULES:
1. First reproduce the COMPLETE problem story with ALL numbers and conditions exactly as given.
2. Then add 2-5 numbered sub-questions that build toward the final answer.
3. Each sub-question asks for ONE concrete intermediate quantity or state.
4. Do NOT add explanatory framing or force a specific solving method.
5. Do NOT leak the final answer. Preserve the answer interface (degrees, fractions, symbolic form).
6. The LAST numbered question must ask for the original target quantity verbatim.

MATH-SPECIFIC GUIDANCE:
- Piecewise / hidden constraint: ask boundary values before the final target.
- Geometry / symmetry: ask invariants (center, radius, sums) not coordinate spam.
- Large numbers (GSM-HARD): every digit from the original MUST appear in the story section.
{dataset_guidance}
Output format (valid JSON only):
{{
    "level": 1,
    "transformed_text": "[full story]\\n\\nAnswer the following questions step by step:\\n1. [Q1]\\n2. [Q2]\\n...",
    "target": "What the original problem asks to find",
    "sub_problems": [
        {{"text": "Sub-question 1", "target": "What step 1 establishes"}},
        {{"text": "Sub-question 2", "target": "What step 2 establishes"}}
    ],
    "rationale": "Brief reason"
}}

Example (GSM8K):
Original: Janet's ducks lay 16 eggs per day. She eats 3 for breakfast and uses 4 for muffins...
transformed_text:
Janet's ducks lay 16 eggs per day. She eats 3 eggs for breakfast and uses 4 eggs to bake muffins each day. She sells remaining eggs at $2 per egg.

Answer the following questions step by step:
1. How many eggs does Janet use for breakfast each day?
2. How many eggs does Janet use for baking muffins each day?
3. How many eggs are left to sell after breakfast and baking?
4. How much money does Janet earn from selling the remaining eggs at $2 per egg?

Now decompose:

Original Problem:
{problem}

Original Answer (for reference only):
{answer}
"""

MATH_FEWSHOT_V06 = """You are decomposing math problems into a short chain of reasoning sub-questions (Logic-style scaffold).

CRITICAL RULES:
1. First reproduce the COMPLETE problem with ALL numbers, conditions, and notation exactly as given.
2. Then add 2-4 sub-questions that guide reasoning toward the answer — NOT mechanical arithmetic drill.
3. For word problems (GSM8K/GSM-HARD): sub-questions may ask for key intermediate quantities at decision points; preserve story numbers exactly.
4. For formal problems (MATH500): ask about strategy, constraints, or invariants — do NOT split into micro-steps like "expand the polynomial" or "what is 99 squared".
5. Do NOT leak the final answer or force a specific solving method.
6. Use Logic-style structure:
   - Header: "Answer step by step:" (NOT "Answer the following questions step by step")
   - Numbered reasoning steps (2-4 items)
   - Closing line: "Finally, state [original target quantity/question in original format]."

MATH-SPECIFIC GUIDANCE:
- Word problems: anchor states at branch points ("before losing 5", "when he turns around").
- Geometry: ask invariants (center, radius, symmetry), not coordinate-by-coordinate spam.
- Keep decomposition minimal and readable — it should feel like a reasoning guide, not a worksheet.
{dataset_guidance}
Output format (valid JSON only):
{{
    "level": 1,
    "transformed_text": "[full problem]\\n\\nAnswer step by step:\\n1. [reasoning step]\\n2. [reasoning step]\\nFinally, state [original target in original format].",
    "target": "What the original problem asks to find",
    "sub_problems": [
        {{"text": "Sub-question 1", "target": "What step 1 establishes"}},
        {{"text": "Sub-question 2", "target": "What step 2 establishes"}}
    ],
    "rationale": "Brief reason"
}}

Example (GSM8K — reasoning scaffold, not drill):
Original: Janet's ducks lay 16 eggs per day. She eats 3 for breakfast and uses 4 for muffins. She sells remaining eggs at $2 each.
Good transformed_text:
Janet's ducks lay 16 eggs per day. She eats 3 eggs for breakfast and uses 4 eggs to bake muffins each day. She sells remaining eggs at $2 per egg.

Answer step by step:
1. How many eggs does Janet use in total before any are sold?
2. How many eggs remain available to sell after her daily use?
3. What total revenue does she earn from selling those eggs at $2 each?
Finally, state how much money Janet earns from selling the remaining eggs at $2 per egg.

Example (MATH500 — minimal strategy steps):
Original: Compute $99^2+99+1$ in your head.
Good transformed_text:
Compute $99^2+99+1$ in your head.

Answer step by step:
1. What algebraic structure or identity could simplify this expression without brute-force squaring?
2. Apply that structure to evaluate the expression efficiently.
Finally, state the value of $99^2+99+1$.

Now decompose:

Original Problem:
{problem}

Original Answer (for reference only):
{answer}
"""

LOGIC_FEWSHOT_V01 = """You are decomposing logical reasoning problems into a short chain of sub-questions.

CRITICAL RULES:
1. First reproduce the COMPLETE background: all premises, constraints, and answer options exactly as given.
2. Then add 2-4 direct sub-questions that build toward the final answer.
3. Preserve ALL options (A/B/C/D or valid/invalid) — do NOT drop or rephrase them.
4. Do NOT leak the correct answer or say "the answer is ...".
5. For Search/Planning/deduction tasks: break constraints into sequential elimination steps.
6. For Explanation/Verification MCQ: separate "identify the claim" from "match the supporting option".
7. For formal/boolean tasks: keep the original expression intact; only add minimal parsing steps if helpful.
8. End with a clear instruction to state the final answer in the original format (option letter, valid/invalid, yes/no).
{dataset_guidance}
Output format (valid JSON only):
{{
    "transformed_text": "[full background]\\n\\nAnswer step by step:\\n1. ...\\n2. ...\\nFinally, state ...",
    "target": "Expected final answer format",
    "sub_problems": [
        {{"text": "Sub-question 1", "target": "What step 1 establishes"}},
        {{"text": "Sub-question 2", "target": "What step 2 establishes"}}
    ],
    "rationale": "Brief reason"
}}

Example (LogiQA - preserve options):
Original: [passage] Question: Which option best supports the researchers' views? Options: (A)... (B)... (C)... (D)...
Good: Reproduce passage + all options, then ask what the researchers' core claim is, what would count as support, which option matches.

Example (BBH logical deduction):
Original: Seven golfers in fixed order. Joe finished first. Mel second-to-last. ... Options (A)-(G).
Good: Reproduce all constraints and options, then ask sequential elimination questions leading to the target position.

Now decompose:

Original Problem:
{problem}

Expected Answer Format (for reference only):
{answer}
"""

CODE_DECOMP_V01 = """You are decomposing a Python coding task into a planning chain BEFORE implementation.

CRITICAL RULES:
1. Preserve the original function signature, docstring requirements, and I/O contract exactly.
2. Do NOT write the final code in transformed_text — only planning questions.
3. Break into 2-4 steps: understand I/O → edge cases → core algorithm → implementation reminder.
4. Do NOT add libraries, classes, or requirements not implied by the original.
5. End with: "Finally, implement the complete Python function satisfying the original specification."
{dataset_guidance}
Output format (valid JSON only):
{{
    "transformed_text": "[original task restated]\\n\\nPlan step by step:\\n1. ...\\n2. ...\\nFinally, implement ...",
    "target": "Complete Python function matching the original spec",
    "sub_problems": [
        {{"text": "What are the inputs and expected outputs?", "target": "I/O contract"}},
        {{"text": "What edge cases must be handled?", "target": "Edge cases"}},
        {{"text": "What is the core algorithm?", "target": "Algorithm plan"}}
    ],
    "rationale": "Brief reason"
}}

Example:
Original: Write a function to sort a dictionary by value.
Good: Restate task, ask what sorting means for dict items, what to return (new dict or list of pairs), what happens with ties, then ask to implement.

Now decompose:

Original Problem:
{problem}
"""

MATH_SYSTEM = (
    "You are a minimal math problem rewriter. Preserve answer formatting. Output valid JSON only."
)
MATH_SYSTEM_V06 = (
    "You are a math reasoning decomposition expert. Write Logic-style scaffolds, not arithmetic worksheets. Output valid JSON only."
)
LOGIC_SYSTEM = (
    "You are a logical reasoning decomposition expert. Preserve all options and constraints. Output valid JSON only."
)
CODE_SYSTEM = (
    "You are a coding task planner. Preserve function signatures. Output valid JSON only."
)


def _resolve_dataset_guidance(record: Dict[str, Any]) -> str:
    dataset = str(record.get("dataset", ""))
    parts = [DATASET_GUIDANCE.get(dataset, "")]
    if dataset == "BBH":
        oid = str(record.get("metadata", {}).get("original_dataset_id", ""))
        task = get_bbh_task(oid)
        parts.append(BBH_SUBTASK_GUIDANCE.get(task, ""))
    return "\n".join(p.strip() for p in parts if p.strip())


def get_prompt(
    domain: str,
    problem: str,
    answer: str = "",
    dataset_guidance: str = "",
    math_policy: str = "n200",
) -> Tuple[str, str, str]:
    """返回 (prompt, system_prompt, policy_id)。"""
    ans = answer if answer else "（未提供）"
    guidance = dataset_guidance.strip()
    if not guidance:
        guidance = ""
    else:
        guidance = "\n" + guidance
    if domain == "math":
        if math_policy == "v06":
            return (
                MATH_FEWSHOT_V06.format(problem=problem, answer=ans, dataset_guidance=guidance),
                MATH_SYSTEM_V06,
                "math_logic_style_v0.6",
            )
        return (
            MATH_FEWSHOT_V05.format(problem=problem, answer=ans, dataset_guidance=guidance),
            MATH_SYSTEM,
            "math_n200_v0.5",
        )
    if domain == "logic":
        return (
            LOGIC_FEWSHOT_V01.format(problem=problem, answer=ans, dataset_guidance=guidance),
            LOGIC_SYSTEM,
            "logic_fewshot_v0.1",
        )
    if domain == "code":
        return (
            CODE_DECOMP_V01.format(problem=problem, dataset_guidance=guidance),
            CODE_SYSTEM,
            "code_decomp_v0.1",
        )
    raise ValueError(f"Unknown domain: {domain}")


def get_prompt_for_record(
    record: Dict[str, Any],
    math_policy: str = "n200",
) -> Tuple[str, str, str]:
    """根据 gold record 注入 dataset guidance。"""
    domain = record.get("domain", "")
    guidance = _resolve_dataset_guidance(record)
    effective_policy = math_policy
    if domain == "math" and math_policy == "hybrid":
        effective_policy = "v06" if record.get("dataset") == "MATH500" else "n200"
    return get_prompt(
        domain,
        record.get("original_text", ""),
        str(record.get("ground_truth", "")),
        dataset_guidance=guidance,
        math_policy=effective_policy,
    )
