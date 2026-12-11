"""TR rule gate: validate_transformation_quality (from problem_type_transformer)."""
from __future__ import annotations
import re
from typing import List, Optional, Tuple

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



def validate_transformation_quality(
    original_text: str,
    transformed_text: str,
    path: str,
    answer_text: Optional[str] = None
) -> Tuple[bool, List[str]]:
    """
    校验转换结果是否满足质量约束：条件保留、阈值一致、避免循环、避免自由变量等。
    Returns:
        (all_passed, list of violation messages)
    """
    violations: List[str] = []
    transformed_lower = (transformed_text or "").lower()
    original_lower = (original_text or "").lower()

    def _strip_nonsemantic_blocks(text: str) -> str:
        # Ignore Asymptote drawing code when checking condition preservation.
        text = re.sub(r"\[asy\].*?\[/asy\]", " ", text or "", flags=re.DOTALL | re.IGNORECASE)
        return text

    def _normalize_token(token: str) -> str:
        return re.sub(r"[\$,\s\\(){}\[\]]", "", token or "").strip().lower()

    number_words = {
        "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
        "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
        "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60,
        "seventy": 70, "eighty": 80, "ninety": 90, "hundred": 100,
    }

    def _word_number_to_int(phrase: str) -> Optional[int]:
        parts = re.split(r"[\s-]+", (phrase or "").lower().strip())
        if not parts:
            return None
        total = 0
        current = 0
        for part in parts:
            if part not in number_words:
                return None
            value = number_words[part]
            if value == 100:
                current = max(current, 1) * 100
            else:
                current += value
        total += current
        return total if total >= 0 else None

    def _extract_percent_word_tokens(text: str) -> List[str]:
        text = _strip_nonsemantic_blocks(text)
        pattern = (
            r"\b("
            r"zero|one|two|three|four|five|six|seven|eight|nine|ten|"
            r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
            r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety"
            r"(?:[\s-](?:one|two|three|four|five|six|seven|eight|nine))?"
            r")\s+percent\b"
        )
        tokens: List[str] = []
        for match in re.finditer(pattern, text, flags=re.IGNORECASE):
            value = _word_number_to_int(match.group(1))
            if value is not None:
                token = f"{value}%"
                if token not in tokens:
                    tokens.append(token)
        return tokens

    def _extract_numeric_tokens(text: str) -> List[str]:
        text = _strip_nonsemantic_blocks(text)
        raw_tokens = re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?(?:/\d+)?%?", text or "")
        tokens: List[str] = []
        for tok in raw_tokens:
            norm = _normalize_token(tok)
            if norm and norm not in tokens:
                tokens.append(norm)
        for tok in _extract_percent_word_tokens(text):
            norm = _normalize_token(tok)
            if norm and norm not in tokens:
                tokens.append(norm)
        return tokens

    def _extract_quantity_words(text: str) -> List[str]:
        keywords = ["half", "twice", "double", "triple"]
        return [kw for kw in keywords if kw in (text or "").lower()]

    # 避免循环：不得引用 "original answer/profit/result" 或 "the value we are finding"
    circular_phrases = [
        "original answer", "original profit", "original result",
        "the value we are finding", "the value we are solving",
        "matches the original", "match the original", "equals the original",
        "verify whether it matches", "such that it matches the"
    ]
    for phrase in circular_phrases:
        if phrase in transformed_lower:
            violations.append(f"Circularity: transformed text references '{phrase}'")

    # 存在性转换应保留“如果存在，具体值是什么”的求值格式（仅当最终目标类型为 1）
    if path and path.endswith("→1"):
        has_if_yes = "if yes" in transformed_lower
        asks_value = (
            "what is" in transformed_lower
            or "what are" in transformed_lower
            or "who is" in transformed_lower
            or "which is" in transformed_lower
            or "which student" in transformed_lower
            or "which object" in transformed_lower
            or "which point" in transformed_lower
            or "exact amount" in transformed_lower
            or "exact value" in transformed_lower
            or "smallest such" in transformed_lower
        )
        if not (has_if_yes and asks_value):
            violations.append("Existence conversion should ask for the concrete answer after 'If yes' (value or object) to preserve answer format")

    # 关键条件保留：原题中的数字/比例词应继续出现在转换题中
    if path:
        original_tokens = _extract_numeric_tokens(original_text)
        transformed_tokens = set(_extract_numeric_tokens(transformed_text))
        missing_tokens = [tok for tok in original_tokens if tok not in transformed_tokens]
        if missing_tokens:
            violations.append(
                "Condition preservation: missing original numeric conditions "
                + ", ".join(missing_tokens[:6])
            )

        original_words = _extract_quantity_words(original_text)
        missing_words = [word for word in original_words if word not in transformed_lower]
        if missing_words:
            violations.append(
                "Condition preservation: missing original quantity words "
                + ", ".join(missing_words[:6])
            )

    # 答案泄露：→1 和 →7 都不得把标准答案直接写进题干（仅匹配最终目标类型）
    if answer_text and path and (path.endswith("→1") or path.endswith("→7")):
        gt = answer_text.split("####")[-1].strip() if "####" in answer_text else answer_text.strip()
        gt_clean = re.sub(r"[\$,\s]", "", gt).strip()
        if gt_clean and len(gt_clean) <= 20 and re.match(r"^[\d\.\/\-]+$", gt_clean):
            original_tokens = set(_extract_numeric_tokens(original_text))
            transformed_tokens = set(_extract_numeric_tokens(transformed_text))
            # Only count as leakage if the answer token newly appears in the transformed
            # question and was not already present as part of the original conditions.
            if gt_clean in transformed_tokens and gt_clean not in original_tokens:
                violations.append(f"Answer leakage: ground truth '{gt_clean}' must NOT appear in the question text (do not reveal the answer)")

    # Search/design → optimization must keep the original target quantity,
    # not switch to asking for an auxiliary error itself.
    if path in {"2→7", "9→7"}:
        target_lower = (transformed_text or "").lower()
        if "minimized error" in target_lower or "minimum possible error" in target_lower:
            violations.append(f"Target preservation: {path} should optimize the original quantity, not ask for the minimized error itself")
        if (
            "minimize the error in determining" in target_lower
            or "minimize the error in calculating" in target_lower
            or "minimize the error in computing" in target_lower
        ):
            violations.append(f"Target preservation: {path} should ask for the original quantity, not optimize the act of determining/calculating it")
        if "minimize the size of the set" in target_lower or "smallest possible number of distinct values" in target_lower:
            violations.append(f"Target preservation: {path} should not change a counting/search question into minimizing set size")
        if "what is the minimum error" in target_lower or "what is the minimized value of this absolute difference" in target_lower:
            violations.append(f"Target preservation: {path} should not ask for a residual/difference value instead of the original answer")
        if "true value" in target_lower and ("minimiz" in target_lower or "absolute difference" in target_lower):
            violations.append(f"Pseudo-optimization: {path} should not refer to a hidden 'true value' while asking for the original answer")
        if "theoretical value" in target_lower and ("minimiz" in target_lower or "difference" in target_lower):
            violations.append(f"Pseudo-optimization: {path} should not optimize deviation from a hidden theoretical value")
        pseudo_optimization_pairs = [
            ("computational error", "Pseudo-optimization"),
            ("discrepancy", "Pseudo-optimization"),
            ("deviation", "Pseudo-optimization"),
            ("residual", "Pseudo-optimization"),
            ("reconstruction error", "Pseudo-optimization"),
            ("accuracy of the computation", "Pseudo-optimization"),
            ("error in alignment", "Pseudo-optimization"),
        ]
        if "minimiz" in target_lower:
            for phrase, label in pseudo_optimization_pairs:
                if phrase in target_lower:
                    violations.append(f"{label}: {path} should not use '{phrase}' as an artificial optimization objective")
        if "alignment between" in target_lower and "direction vectors" in target_lower:
            violations.append(f"Pseudo-optimization: {path} should not rephrase angle computation as minimizing alignment error between direction vectors")
        if "error between the rectangular coordinates" in target_lower or "corresponding polar representation" in target_lower:
            violations.append(f"Pseudo-optimization: {path} should not recast coordinate conversion as minimizing representation error")

    # ── 新增：最终问句检查 ──
    if transformed_text:
        # 最后 300 字符内是否有问号
        tail = transformed_text[-300:].strip()
        if "?" not in tail:
            violations.append("Final question: transformed text must end with a clear question (a sentence ending with '?')")

    # ── 新增：高危 phrasing 检查 ──
    dangerous_patterns = [
        (r"search for\s+all possible", "Dangerous phrasing: exhaustive search"),
        (r"identify\s+all possible", "Dangerous phrasing: exhaustive identification"),
        (r"list\s+all possible", "Dangerous phrasing: exhaustive listing"),
        (r"for each.*verify", "Dangerous phrasing: verify-each pattern"),
        (r"verify whether.*(satisfies|is equal to|equals)", "Dangerous phrasing: verify-equality pattern"),
        (r"prove that.*is equal to", "Dangerous phrasing: prove-equality pattern"),
        (r"if such.*exists.*prove", "Dangerous phrasing: existence-proof pattern"),
        (r"identify which.*(yields|is the best|is the correct)", "Dangerous phrasing: selection pattern"),
        (r"select the (best|optimal|correct)", "Dangerous phrasing: select-best pattern"),
        (r"such that all (the )?conditions are satisfied", "Dangerous phrasing: all-conditions-satisfied pattern"),
    ]
    for pattern, msg in dangerous_patterns:
        if re.search(pattern, transformed_lower):
            violations.append(msg)

    # ── 新增：目标漂移检查 ──
    def _extract_last_question(text: str) -> str:
        sentences = re.split(r"(?<=[.!?])\s+", (text or ""))
        for s in reversed(sentences):
            s = s.strip()
            if not s:
                continue
            if "?" in s:
                return s
            if re.search(r"\b(identify|search for|find|calculate|determine|compute|verify|prove|show|list)\b", s, re.I):
                return s
        return text[-200:] if len(text) > 200 else text

    orig_q = _extract_last_question(original_text).lower()
    var_q = _extract_last_question(transformed_text).lower()

    compute_markers = [
        "how much", "how many", "what is the value", "what is the number",
        "what is the total", "what is the distance", "what is the speed",
        "what is the area", "what is the profit", "what is the cost",
        "find the", "calculate the", "compute the", "determine the",
        "evaluate", "simplify", "solve for",
    ]
    select_markers = ["identify which", "which of the", "which plan", "which option", "select the", "choose the", "decide which"]
    verify_markers = ["verify whether", "prove that", "show that", "demonstrate that", "confirm that", "justify that"]

    orig_is_compute = any(m in orig_q for m in compute_markers)
    var_is_select = any(m in var_q for m in select_markers)
    var_is_verify = any(m in var_q for m in verify_markers)

    if orig_is_compute and var_is_select:
        violations.append("Goal drift: compute → select (answer interface changed)")
    if orig_is_compute and var_is_verify:
        has_value_followup = (
            ("if yes" in var_q or "if so" in var_q) and
            any(v in var_q for v in ["what is", "what are", "find the", "determine the", "calculate the"])
        ) or ("what is" in var_q)
        if not has_value_followup:
            violations.append("Goal drift: compute → verify without value follow-up (answer interface changed)")
    if "all possible" in var_q and "all possible" not in orig_q:
        violations.append("Goal drift: introduced enumeration (answer interface changed)")

    return (len(violations) == 0, violations)


