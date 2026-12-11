"""TR conversion prompt builder (from problem_type_transformer.create_type_transformation_prompt).

Human-readable type cards live in `types/01.md`…`12.md` (Train uses 2–10).
Path-specific lab system prompts: `paths/*.md`.
Runtime still builds one shared user prompt via `create_type_transformation_prompt`.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, Optional

_TYPES_DIR = Path(__file__).resolve().parent / "types"


def load_type_catalog() -> Dict[int, Dict[str, str]]:
    """Load canonical asks from `types/NN.md` for documentation / sanity checks."""
    out: Dict[int, Dict[str, str]] = {}
    for path in sorted(_TYPES_DIR.glob("[0-9][0-9].md")):
        n = int(path.stem)
        text = path.read_text(encoding="utf-8")
        title_m = re.search(r"^# Type \d+ — (.+)$", text, re.M)
        ask_m = re.search(r"^## Canonical ask\s*\n+>\s*(.+)$", text, re.M)
        out[n] = {
            "name": (title_m.group(1).strip() if title_m else ""),
            "ask": (ask_m.group(1).strip() if ask_m else ""),
            "path": str(path.relative_to(Path(__file__).resolve().parent)),
        }
    return out


PROBLEM_TYPES = {
    1: "存在/可行性 (Existence/Feasibility)",
    2: "搜索/识别 (Search/Identification)",
    3: "结构化归类 (Structured Classification)",
    4: "估计/预测 (Estimation/Prediction)",
    5: "解释/归因 (Explanation/Attribution)",
    6: "因果/干预 (Causality/Intervention)",
    7: "优化/取舍 (Optimization/Trade-off)",
    8: "规划/序列决策 (Planning/Sequential Decision)",
    9: "设计/合成 (Design/Synthesis)",
    10: "验证/校验/保证 (Verification/Validation/Guarantee)",
    11: "诊断/恢复 (Diagnosis/Recovery)",
    12: "控制/适应 (Control/Adaptation)"
}

# 常见转换路径
TRANSFORMATION_PATHS = {
    "direct": {
        "2→1": "搜索/识别 → 存在/可行性",
        "7→1": "优化/取舍 → 存在/可行性",
        "9→1": "设计/合成 → 存在/可行性",
        "10→1": "验证/校验 → 存在/可行性"
    },
    "two_step": {
        "3→7→1": "结构化归类 → 优化 → 存在性",
        "4→7→1": "估计/预测 → 优化 → 存在性",
        "5→2→1": "解释/归因 → 搜索 → 存在性",
        "6→10→1": "因果/干预 → 验证 → 存在性",
        "8→2→1": "规划/序列决策 → 搜索 → 存在性",
        "12→7→1": "控制/适应 → 优化 → 存在性"
    },
    "multi_step": {
        "11→5→2→1": "诊断/恢复 → 解释 → 搜索 → 存在性"
    }
}



DATASET_SPECIFIC_ADDENDUMS = {
    "GSM8K": """## DATASET-SPECIFIC GUIDANCE (GSM8K)

GSM8K problems are straightforward grade-school word problems. For these:
- **Same-type or minimal rephrase is usually optimal.** Do NOT force complex cross-type transformations.
- If you do transform, keep the story-like, natural language feel.
- Avoid abstract verification/search framing; keep the question as a direct calculation.
- The final question should still read like a simple word problem ending with "what is ...?".""",

    "GSM-HARD": """## DATASET-SPECIFIC GUIDANCE (GSM-HARD)

GSM-HARD problems involve large numbers, extreme percentages, or counter-intuitive intermediate results. For these:
- **Use decomposition scaffolding**: "by identifying the key quantities/rates/times, then compute the total".
- **Use equality anchoring**: "Search for the exact [target] such that [the precise defining equality from the original] is satisfied."
- **Explicitly allow non-integer / negative / fractional / extreme intermediate values**: "Report exact mathematical results even if they appear unusual. Do not round or reject values that seem extreme."
- Do NOT encode unstated feasibility assumptions (e.g., "must be non-negative", "must be a whole number") into the constraints.""",

    "MATH500": """## DATASET-SPECIFIC GUIDANCE (MATH500)

MATH500 problems are formal mathematics (algebra, geometry, number theory, etc.). For these:
- **Preserve ALL mathematical expressions, formulas, equations, and geometric descriptions EXACTLY.**
- Do NOT expand, factor, simplify, or rewrite algebraic expressions.
- Do NOT convert geometric configurations into coordinate-plane representations unless the original already does.
- For geometry problems, avoid 2→10 (Search→Verification) transformations.
- Keep the final question asking for the same mathematical object/value (angle, area, expression, number, etc.).""",

    "BBH": """## DATASET-SPECIFIC GUIDANCE (BBH)

BBH problems are challenging logical reasoning / multi-step inference tasks. For these:
- Preserve the exact logical constraints and options.
- If transforming a classification/controversy problem, focus on causal/argumentative structure (e.g., 3→6) without changing the answer interface.
- Do NOT introduce exhaustive enumeration over options unless the original explicitly asks for it.
- Keep the answer format identical (option letter, specific name, etc.).""",

    "LogiQA": """## DATASET-SPECIFIC GUIDANCE (LogiQA)

LogiQA problems are logical reading-comprehension / argument analysis. For these:
- Preserve the narrative and the logical relations (premises, conclusions, disagreements).
- Transformations should help expose the argument structure, not replace it.
- Do NOT change the answer interface (option letter or specific answer).
- Avoid turning the problem into a pure search/enumeration task.""",

    "HumanEval": """## DATASET-SPECIFIC GUIDANCE (HumanEval)

HumanEval problems are Python coding tasks with function signatures and docstrings. For these:
- **Preserve the function signature and docstring structure.**
- If transforming (e.g., 2→7), reframe the docstring without changing the function name, parameters, or return type.
- The transformed prompt must still be a self-contained coding problem ending with a clear task/question.
- Do NOT change the input/output format or add extra helper requirements.""",

    "MBPP-full": """## DATASET-SPECIFIC GUIDANCE (MBPP-full)

MBPP-full problems are Python coding tasks, often with short function descriptions. For these:
- **Preserve the intended function signature and behavior.**
- If transforming (e.g., 2→7), reframe the task description but keep the same input/output contract.
- The final question must clearly ask for the Python function/code.
- Do NOT introduce external libraries not implied by the original.""",

    "MBPP-sanitized": """## DATASET-SPECIFIC GUIDANCE (MBPP-sanitized)

MBPP-sanitized problems are cleaned Python coding tasks. For these:
- **Preserve the function signature and the core computation goal.**
- If transforming (e.g., 2→7), reframe as an optimization/constraint task but keep the same return value and interface.
- The final question must clearly ask for the Python function/code.
- Avoid over-complicating the problem with unnecessary verification steps.""",
}



def _get_dataset_addendum(dataset: Optional[str]) -> str:
    """根据 dataset 返回特定的 addendum；未知 dataset 返回空字符串。"""
    if not dataset:
        return ""
    # 兼容大小写和常见变体
    key = dataset.strip()
    if key in DATASET_SPECIFIC_ADDENDUMS:
        return DATASET_SPECIFIC_ADDENDUMS[key]
    # 尝试大小写不敏感匹配
    for k in DATASET_SPECIFIC_ADDENDUMS:
        if k.lower() == key.lower():
            return DATASET_SPECIFIC_ADDENDUMS[k]
    return ""



def create_type_transformation_prompt(
    problem_text: str,
    original_type: int,
    target_type: int,
    transformation_path: Optional[str] = None,
    answer_text: Optional[str] = None,
    dataset: Optional[str] = None,
) -> str:
    """
    创建问题类型转换的Prompt
    
    Args:
        problem_text: 原始问题文本
        original_type: 原问题类型（1-12）
        target_type: 目标问题类型（1-12）
        transformation_path: 转换路径（如"7→1", "5→2→1"）
        answer_text: 可选，原题答案（用于 7→1/2→1 等存在性转换的阈值，保证阈值一致）
    """
    
    original_type_name = PROBLEM_TYPES.get(original_type, f"类型{original_type}")
    target_type_name = PROBLEM_TYPES.get(target_type, f"类型{target_type}")
    
    # 根据转换路径生成说明
    path_description = ""
    if transformation_path:
        if "→" in transformation_path:
            steps = transformation_path.split("→")
            path_description = f"\n转换路径: {' → '.join([PROBLEM_TYPES.get(int(s), f'类型{s}') for s in steps])}"
    
    # 从 answer 中提取最终答案（仅用于理解题意；禁止写入题干，否则泄露答案）
    ground_truth_line = ""
    if answer_text:
        gt = answer_text.split("####")[-1].strip() if "####" in answer_text else answer_text.strip()
        if gt:
            ground_truth_line = f"\n**Ground truth answer** (for your reference only; do NOT put this value in the transformed question text — that would leak the answer): {gt}\n"

    # dataset-specific addendum
    dataset_addendum = _get_dataset_addendum(dataset)
    if dataset_addendum:
        dataset_addendum = f"\n{dataset_addendum}\n"
    else:
        dataset_addendum = ""

    prompt = f"""You are an expert problem-representation designer. Transform the following problem from Problem Type {original_type} to Problem Type {target_type}.

Original Problem Type: {original_type_name}
Target Problem Type: {target_type_name}
{path_description}
{ground_truth_line}

Original Problem:
{problem_text}

## ABSOLUTE HARD CONSTRAINTS (violating any of these makes the transformation INVALID)

1. **Semantic equivalence**: The transformed problem must have exactly the same answer as the original. Do not add, remove, or alter any constraint, number, or relationship.

2. **Goal preservation + answer-interface preservation** (THE MOST IMPORTANT RULE):
   - The final question MUST ask for the EXACT SAME unknown quantity/object as the original.
   - The answer TYPE, PRECISION, and FORMAT must remain identical (number → number, expression → expression, option letter → option letter, code → code).
   - NEVER convert a "compute/find the value" problem into "identify which option/plan/entity", "verify whether", "prove that", or "list all possible".
   - NEVER convert a scalar computation into an enumeration, selection, or existence check without a value follow-up.

3. **Final question requirement** (NON-NEGOTIABLE): The transformed text MUST end with a clear, explicit question (a sentence ending with "?") that asks for the preserved target. Do NOT end with a statement, instruction, or declaration. This is especially critical for Type 6 (Causality/Intervention) outgoing conversions (6→4, 6→10, 6→3, etc.): do NOT leave the text as a causal discussion or proof sketch. Always re-anchor with "What is [the target]?" / "Compute [the target]." / "Report [the target] as your final answer." Before outputting, verify that the last 200 characters contain "?".

4. **Condition preservation** (NON-NEGOTIABLE): Retain ALL numerical values, constraints, given data, units, percentages, named entities, and worked-example values from the original (e.g. "16 eggs", "$2 per egg", "2 bolts", "150%", "3/4", "12.5 meters", 121, 144, function definitions, option labels (A)/(B)/(C)). Do NOT drop, round, or paraphrase away operative numbers. The transformed problem must be self-contained and solvable from its own text alone.

5. **No answer leakage**: Never put the ground-truth answer value in the question text.

6. **No circularity**: Do NOT refer to "the original answer", "the value we are solving for", "the profit we are finding", or "verify whether it matches the original result".

7. **Forbidden dangerous phrasings** (NEVER use these unless the original problem literally asks for it):
   - "Search for / identify / list all possible values / combinations / candidates ... for each verify / check"
   - "Verify whether [the answer / the value] satisfies / is equal to [condition or ground truth]. If such exists, prove / provide a proof or counterexample."
   - "Search for the number ... such that ALL the given conditions are satisfied" (this often encodes unstated feasibility biases).
   - "Identify which [plan/option/entity] yields / is the best / is the correct one"
   - "Select the best / optimal / correct ..."

8. **No pseudo-optimization**: For search/design → optimization conversions (especially 2→7 and 9→7), do NOT rewrite a direct computation/construction problem as "minimize the error/difference from the true/theoretical value." The final question must still ask for the original target object or quantity, not a residual.

9. **Forbidden pseudo-optimization wording**: For 2→7 and 9→7, avoid "computational error", "discrepancy", "deviation", "alignment error", "residual", "accuracy of the computation", "true value", and "theoretical value" as the thing being minimized.

10. **No spurious free variables**: When converting to optimization (e.g. 2→7), do NOT say "choose X to maximize Y" if X is uniquely determined by the problem.

11. **Existence + answer format**: For any →1 conversion, preserve the original answer type. If the original asks for a value, ask "If yes, what is the [specific quantity]?". If the original asks for an object/person/choice, ask "If yes, who/which [object] is it?"

12. **Worked-example preservation**: For any →1 conversion, keep explicit worked-example values that define task semantics.

## PROBLEM-SPECIFIC SCAFFOLDING GUIDANCE

Use the following techniques ONLY when they genuinely help the solver, and ALWAYS keep the final target identical:

- **Large-number arithmetic / poison data**: Help the solver decompose by saying "by identifying the key quantities/rates/times, then compute the total" or "Search for the exact [target] such that [the precise defining equality from the original] is satisfied. Report exact mathematical results even if they appear negative, fractional, or extreme."
- **Multi-step processes / state tracking**: Use "Ensure that all intermediate distances/states/amounts during each segment/step are accounted for" as an explicit checklist.
- **Algebra / word problems**: "Define variables for the unknowns, translate each condition into an equation, substitute and simplify, then report [the target]."
- **Money / precision**: Preserve standard rounding and decimal precision; do not force integer answers unless explicitly required.

WARNING: "List / identify all quantities / intermediates" is a double-edged sword. It helps on pure scalar calculations but harms on range/combination/extremum problems.

## IN-CONTEXT EXAMPLES

### Example 1 — Goal drift (BAD vs GOOD)
- Original: "How much total money does Janet make at the farmers' market?"
- BAD (7→2): "Identify which purchase plan yields the highest profit." → changes target to selecting a plan.
- GOOD (7→2): "Search for the total amount Janet earns under the given conditions. What is the total amount?" → same target, same answer type.

### Example 2 — Verification meta-phrasing (BAD vs GOOD)
- Original: "What is the least positive angle θ satisfying ...?"
- BAD (2→10): "Verify whether a least positive angle exists. If such θ exists, prove it satisfies the condition." → changes output to proof/yes-no.
- GOOD (2→10): "Verify whether the least positive angle θ satisfies the condition. If yes, what is the value of θ?" → keeps the concrete value target.

### Example 3 — Exhaustive search on scalar problem (BAD vs GOOD)
- Original: "What is the total number of peaches?"
- BAD (2→?): "List all possible ways to distribute the peaches, then count them." → induces enumeration + changes answer interface.
- GOOD: "Identify the quantities (rate, time) and compute the total number of peaches. What is the total?" → decomposition scaffolding, same target.

## PATH-SPECIFIC RULES

**Type Definitions**:
- Type 1 (Existence/Feasibility): "Does there exist x such that C(x) is true?"
- Type 2 (Search/Identification): "Find all x in S such that P(x) is true"
- Type 3 (Structured Classification): "Classify objects into categories and sort them"
- Type 4 (Estimation/Prediction): "Estimate/predict the value of indicator Y"
- Type 5 (Explanation/Attribution): "Explain why phenomenon Y is driven by factors X1, X2, ..."
- Type 6 (Causality/Intervention): "Evaluate the causal effect of intervention I on indicator Y"
- Type 7 (Optimization/Trade-off): "Choose x to maximize/minimize f(x) under constraints C"
- Type 8 (Planning/Sequential Decision): "Find a sequence of actions [a1, a2, ..., an] to achieve goal"
- Type 9 (Design/Synthesis): "Construct object x that satisfies specification S"
- Type 10 (Verification/Validation): "Prove that system S satisfies property P, or give a counterexample"
- Type 11 (Diagnosis/Recovery): "Identify root cause R and provide recovery solution"
- Type 12 (Control/Adaptation): "Design strategy π to keep indicator stable in range [T1, T2]"

**7→1 (Optimization → Existence)**:
1. Transform "find maximum/minimum value" to "does there exist a value satisfying the conditions? If yes, what is it?"
2. Do NOT put the ground truth answer in the question.
3. Preserve all original conditions explicitly.
4. Example: "How much money does she make?" (answer: $18) → "Is it possible for Janet to earn some positive amount at the farmers' market each day under the given conditions (16 eggs, 3 for breakfast, 4 for baking, $2 per egg)? If yes, what is the exact amount she earns?"

**9→1 (Design/Synthesis → Existence)**:
- Ask "Does there exist ... satisfying the given conditions? If yes, what is the [quantity]?" Do NOT include the ground truth value.

**10→2 (Verification → Search)**:
1. Transform "prove/verify property P" to "search for instances that satisfy P".
2. Specify the search space explicitly.
3. The final question MUST still ask for the concrete value/object.
4. Example: "Prove x² + y² = 1" → "In the space of points (x, y) where x, y ∈ [-1, 1], search for all points on the unit circle such that x² + y² = 1. For each candidate point, verify whether x² + y² = 1. What is/are the point(s)?"

**10→7 (Verification → Optimization)**:
1. Transform "prove property P" to "optimize an objective function".
2. Define an error/cost function that does NOT contain the answer.
3. Example: "Prove max f(x) = 1/4" → "Find the maximum value of f(x) subject to constraints. What is the maximum value?"

**10→1 (Verification → Existence) - USE WITH CAUTION**:
- Use counterexample existence only when the property is uncertain.

**2→1 (Search → Existence)**:
- Transform "find all instances" to "does there exist at least one instance?"
- Keep the same answer format with "If yes, what is ...?"
- Preserve all numbers and worked-example values.

**2→7 (Search → Optimization)**:
- Do NOT introduce free variables when X is fixed.
- Do NOT leak the answer.
- Preserve the original target quantity; never ask for "the minimized error".
- Never use fake optimization wrappers ("minimize the computational error", "minimize the deviation", etc.).

**9→7 (Design/Synthesis → Optimization)**:
- Preserve the original output object; never ask for a minimized residual.

**7→2 (Optimization → Search)**:
- Preserve all numbers and conditions so the problem is self-contained.

**Type 6 outgoing (Causality/Intervention → any target)**:
- Type 6 problems often discuss causal effects or interventions. When recasting to another type, the final text MUST still end with a concrete "?" asking for the original target quantity, object, or decision. Do NOT output a causal explanation, proof, or statement without a final question.

**5→2→1 (Explanation → Search → Existence)**:
- Transform "explain why" to "search for key factors" then to "does there exist a factor satisfying the criterion?"

**8→2→1 (Planning → Search → Existence)**:
- Transform "plan a sequence" to "search for a path" then to "does there exist a feasible path?"

{dataset_addendum}

## OUTPUT FORMAT

Return a single JSON object:
{{
    "transformed_text": "The complete transformed problem text. Must include all premises and MUST end with a clear, explicit question that asks for the original target.",
    "target": "What the solver should output (must match the original problem's target and format)",
    "original_problem_type": "{original_type_name}",
    "transformed_problem_type": "{target_type_name}",
    "original_type_number": {original_type},
    "transformed_type_number": {target_type},
    "transformation_path": "{transformation_path or f'{original_type}→{target_type}'}",
    "reasoning_change": "How the reasoning approach changes from Type {original_type} to Type {target_type}",
    "rationale": "Why this transformation is appropriate for this problem"
}}

## SELF-CHECK BEFORE OUTPUT

Verify all of the following in your transformed text:
- [ ] The final sentence ends with "?" and asks for the original target quantity/object. (If not, add "What is ...?" at the end.)
- [ ] The answer type, precision, and format are identical to the original.
- [ ] No forbidden phrasing from the dangerous-phrasing list is used.
- [ ] No ground-truth answer value appears in the question.
- [ ] All original numbers, units, percentages, fractions, decimals, named entities, and worked examples are preserved; nothing was dropped or rounded.
- [ ] The target is not drifted into selection, verification, or enumeration.

Respond with ONLY the JSON object (no markdown code blocks, no extra commentary).
"""
    return prompt


