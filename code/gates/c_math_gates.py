#!/usr/bin/env python3
"""
Heuristic quality gates for C-v2 math representations.

These checks are intentionally lightweight. They catch obvious representation
shape errors before manual audit or solver validation, but they are not a
replacement for semantic equivalence review.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Set


@dataclass
class C2QualityResult:
    level: int
    valid: bool = True
    score: int = 100
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    details: Dict[str, Any] = field(default_factory=dict)

    def add_error(self, code: str, penalty: int = 25) -> None:
        self.errors.append(code)
        self.score = max(0, self.score - penalty)
        self.valid = False

    def add_warning(self, code: str, penalty: int = 5) -> None:
        self.warnings.append(code)
        self.score = max(0, self.score - penalty)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# ---------------------------------------------------------------------------
# Regexes
# ---------------------------------------------------------------------------
_NUMBER_RE = re.compile(r"(?<![A-Za-z])[-+]?\d+(?:,\d{3})*(?:\.\d+)?(?:/\d+)?%?")
_FORMAL_ASSIGNMENT_RE = re.compile(r"\b(?:let|set|define)\s+[A-Za-z]\b", re.I)
_EQUATION_RE = re.compile(r"[A-Za-z0-9)}\]]\s*[=<>]\s*[A-Za-z0-9({\[]")
_RETURN_RE = re.compile(r"\breturn\b", re.I)
_PROSE_WORD_RE = re.compile(
    r"\b(the|therefore|because|since|where|which|find|calculate|compute|determine|question|given|relation|target)\b",
    re.I,
)
_VARIABLE_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9_]*\b")
_OLD_SCHEMA_KEYS_RE = re.compile(r"\b(concept_tags|key_values|formula)\b", re.I)
_PERCENTAGE_RE = re.compile(r"\d+(?:\.\d+)?%")
_UNIT_WORDS_CN = ("元", "美元", "米", "千米", "厘米", "毫米", "秒", "分钟", "小时", "天", "周", "年", "个", "只", "条", "本", "张", "升", "毫升", "千克", "克", "斤", "吨", "度", "亩", "公顷")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def extract_numbers(text: str) -> Set[str]:
    result: Set[str] = set()
    for m in _NUMBER_RE.finditer(text or ""):
        num = m.group(0)
        end = m.end()
        # Skip list markers like "1.", "2." at the beginning of a line.
        if end < len(text) and text[end] == ".":
            line_start = text.rfind("\n", 0, m.start()) + 1
            prefix = text[line_start:end + 1].strip()
            if re.match(r"^\d+\.$", prefix) and (end + 1 >= len(text) or text[end + 1].isspace()):
                continue
        result.add(num.replace(",", ""))
    return result


def _normalize_number(s: str) -> Optional[float]:
    """Try to parse a numeric string to float for equivalence comparison."""
    s = s.replace(",", "")
    # Handle simple fractions like 3/4
    if "/" in s and s.count("/") == 1 and "%" not in s:
        try:
            num, den = s.split("/")
            return float(num) / float(den)
        except (ValueError, ZeroDivisionError):
            pass
    try:
        return float(s)
    except ValueError:
        return None


def missing_numbers(source_text: str, candidate_text: str) -> List[str]:
    """Return numeric tokens from source that appear to be missing in candidate."""
    source_numbers = extract_numbers(source_text)
    candidate_numbers = extract_numbers(candidate_text)

    # Build normalized maps
    source_norm: Dict[float, str] = {}
    for sn in source_numbers:
        nf = _normalize_number(sn)
        if nf is not None:
            source_norm[nf] = sn

    candidate_norm: Set[float] = set()
    for cn in candidate_numbers:
        nf = _normalize_number(cn)
        if nf is not None:
            candidate_norm.add(nf)

    missing: List[str] = []
    for nf, original in source_norm.items():
        # Allow small float tolerance
        if not any(abs(nf - cf) < 1e-9 for cf in candidate_norm):
            missing.append(original)
    return sorted(missing)


def _contains_any(text: str, needles: Iterable[str]) -> bool:
    low = (text or "").lower()
    return any(n.lower() in low for n in needles)


def _text_similarity(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a, b).ratio()


def _extract_variables(text: str, exclude: Optional[Set[str]] = None) -> Set[str]:
    """Extract likely variable names (single-letter or short camel words)."""
    exclude = exclude or set()
    found: Set[str] = set()
    for m in _VARIABLE_RE.finditer(text or ""):
        w = m.group(0)
        # Filter out common English words and math function names
        if w.lower() in {
            "let", "given", "relation", "relations", "target", "return",
            "solve", "count", "sum", "max", "min", "abs", "sin", "cos",
            "tan", "log", "exp", "sqrt", "pi", "if", "else", "for", "in",
            "and", "or", "not", "true", "false", "null", "none",
            "the", "and", "are", "area", "volume", "length", "width",
            "height", "base", "perimeter", "ratio", "proportion",
            "probability", "sample", "space", "favorable", "even", "odd",
            "where", "which", "what", "how", "many", "much", "find",
            "calculate", "compute", "determine", "question", "answer",
        }:
            continue
        if w in exclude:
            continue
        found.add(w)
    return found


# ---------------------------------------------------------------------------
# Level 1 checks
# ---------------------------------------------------------------------------
def check_l1(problem_text: str, l1: Dict[str, Any]) -> C2QualityResult:
    text = str(l1.get("text", "")).strip()
    result = C2QualityResult(level=1)

    if not text:
        result.add_error("l1_empty", 40)
        return result

    if str(l1.get("representation_type", "")) != "proposition_text":
        result.add_warning("l1_wrong_representation_type")

    # Check for old schema leakage
    if _OLD_SCHEMA_KEYS_RE.search(text):
        result.add_error("l1_contains_old_schema")

    # Check for formal assignments (e.g. "Let x be ..."), but allow unit conversions
    # like "1 min = 60 s" which are factual, not variable modeling.
    if _FORMAL_ASSIGNMENT_RE.search(text):
        result.add_error("l1_contains_formal_assignment")
    if _EQUATION_RE.search(text):
        # Allow simple unit/fact equalities (e.g. "1.5 minutes = 90 seconds")
        # by checking if the equation involves single-letter variables on both sides.
        eq_match = _EQUATION_RE.search(text)
        if eq_match:
            eq_span = eq_match.group(0)
            # If both sides have at least one single-letter variable, it's a model
            if re.search(r"\b[a-zA-Z]\b", eq_span):
                result.add_error("l1_contains_equation_model")
            else:
                result.add_warning("l1_contains_non_variable_equation")

    if not _contains_any(text, ["question:", "问题：", "求", "find", "what is",
                                  "计算", "问", "是多少", "求出", "找出", "确定"]):
        result.add_error("l1_missing_target")

    nums_missing = missing_numbers(problem_text, text)
    if nums_missing:
        result.add_error("l1_missing_numbers", 15)
        result.details["missing_numbers"] = nums_missing

    sim = _text_similarity(problem_text, text)
    if sim > 0.92:
        result.add_error("l1_too_close_to_original", 20)
        result.details["similarity"] = round(sim, 3)
    elif sim > 0.80:
        result.add_warning("l1_close_to_original")
        result.details["similarity"] = round(sim, 3)

    if len(text) > max(400, int(len(problem_text) * 1.3)):
        result.add_warning("l1_too_verbose")

    return result


# ---------------------------------------------------------------------------
# Level 2 checks
# ---------------------------------------------------------------------------
def check_l2(problem_text: str, l1_text: str, l2: Dict[str, Any]) -> C2QualityResult:
    text = str(l2.get("text", "")).strip()
    result = C2QualityResult(level=2)

    if not text:
        result.add_error("l2_empty", 40)
        return result

    if str(l2.get("representation_type", "")) != "relation_model":
        result.add_warning("l2_wrong_representation_type")

    # 1. Variable declaration (content-based)
    has_var_declaration = bool(re.search(
        r"\b(let|设|define|令|假设)\s+[A-Za-z]", text, re.I
    ))
    if not has_var_declaration:
        result.add_error("l2_missing_variable_declaration")

    # 2. Known conditions (content-based: check number preservation)
    nums_missing = missing_numbers(problem_text, text)
    if len(nums_missing) >= 3:
        result.add_error("l2_missing_known_conditions", 15)
        result.details["missing_numbers"] = nums_missing
    elif nums_missing:
        result.add_warning("l2_missing_some_numbers")
        result.details["missing_numbers"] = nums_missing

    # 3. Relations / constraints (content-based)
    has_formal_eq = bool(_EQUATION_RE.search(text))
    has_assignment = bool(re.search(r"\b[A-Za-z]\s*=\s*\d", text))
    has_relation_words = _contains_any(text, [
        "=", "等于", "是", "倍", "比", "ratio", "proportion",
        "方程", "equation", "formula", "函数", "depends", "dependent",
    ])
    if not has_formal_eq and not has_assignment and not has_relation_words:
        result.add_error("l2_missing_relations")

    # 4. Target / solving intent (content-based)
    has_target = _contains_any(text, [
        "求", "计算", "问", "找出", "确定", "求解", "目标", "goal",
        "find", "compute", "calculate", "determine", "solve for",
        "target", "return", "what is", "how many", "how much",
    ])
    if not has_target:
        result.add_error("l2_missing_target")

    # 5. L1 -> L2 number consistency (warning only)
    l1_nums_missing = missing_numbers(l1_text, text)
    if l1_nums_missing:
        result.add_warning("l2_missing_l1_numbers")
        result.details["missing_l1_numbers"] = l1_nums_missing

    # 6. Percentage base anchor (warning only)
    if "%" in problem_text and "%" in text:
        if not _contains_any(text, ["base", "基数", "original", "基准", "参照", "of the original"]):
            result.add_warning("l2_percentage_base_unanchored")

    # 7. Variable coverage heuristic (warning only)
    l1_vars = _extract_variables(l1_text)
    l2_vars = _extract_variables(text)
    l1_single = {v for v in l1_vars if len(v) == 1}
    l2_single = {v for v in l2_vars if len(v) == 1}
    if l1_single and not l2_single.issuperset(l1_single):
        missing_vars = sorted(l1_single - l2_single)
        if missing_vars:
            result.add_warning("l2_variables_not_cover_l1")
            result.details["missing_l1_variables"] = missing_vars

    return result


# ---------------------------------------------------------------------------
# Level 3 checks
# ---------------------------------------------------------------------------
def check_l3(l2_text: str, l3: Dict[str, Any]) -> C2QualityResult:
    text = str(l3.get("text") or l3.get("executable") or "").strip()
    result = C2QualityResult(level=3)

    if not text:
        result.add_error("l3_empty", 40)
        return result

    if str(l3.get("representation_type", "")) != "executable_form":
        result.add_warning("l3_wrong_representation_type")

    if not _RETURN_RE.search(text):
        result.add_error("l3_missing_return")

    if not any(token in text for token in ["=", "solve(", "count(", "{", "[", ";"]):
        result.add_error("l3_not_executable_like")

    prose_hits = _PROSE_WORD_RE.findall(text)
    if len(prose_hits) >= 6:
        result.add_error("l3_contains_excessive_prose", 15)
        result.details["prose_hits"] = prose_hits[:12]
    elif prose_hits:
        result.add_warning("l3_contains_some_prose")
        result.details["prose_hits"] = prose_hits[:12]

    nums_missing = missing_numbers(l2_text, text)
    if len(nums_missing) >= 3:
        result.add_error("l3_missing_many_l2_numbers", 15)
    elif nums_missing:
        result.add_warning("l3_missing_l2_numbers")
    if nums_missing:
        result.details["missing_l2_numbers"] = nums_missing

    # Target interface drift: check that L3 return mentions core variables from L2 target
    # Use loose word matching to handle underscore-separated vs space-separated names.
    l2_target = str(l2_text).lower().split("target:")[-1].split("\n")[0] if "target:" in l2_text.lower() else ""
    if not l2_target:
        # Fallback: last line of L2 text
        lines = [ln.strip() for ln in str(l2_text).lower().splitlines() if ln.strip()]
        if lines:
            l2_target = lines[-1]
    if l2_target:
        _stop = {"", "the", "her", "his", "their", "a", "an", "be", "to", "find", "compute", "calculate", "return", "target", "and", "of", "for", "in", "is", "are", "after", "per", "total", "such", "that", "where", "number", "minimum", "maximum", "years", "later"}
        # Strip punctuation before splitting
        l2_clean = re.sub(r"[^\w\s_]+", " ", l2_target)
        l3_return_part = text.lower().split("return")[-1].strip(" ;")
        l3_clean = re.sub(r"[^\w\s_]+", " ", l3_return_part)
        l2_words = set(re.split(r"[\s_]+", l2_clean)) - _stop
        l3_words = set(re.split(r"[\s_]+", l3_clean)) - _stop
        if l2_words and l3_words and not any(w in l3_words for w in l2_words if len(w) >= 1):
            result.add_warning("l3_target_interface_drift")
            result.details["l2_target_words"] = sorted(l2_words)
            result.details["l3_return_words"] = sorted(l3_words)

    # Unit / percentage anchoring: if L2 mentions % or units, L3 should still contain the raw numbers
    if "%" in l2_text:
        # L3 should still mention the percentage value or the base number
        pct_nums = extract_numbers(l2_text)
        l3_nums = extract_numbers(text)
        if pct_nums and not any(n in l3_nums for n in pct_nums):
            result.add_warning("l3_unit_or_percentage_unanchored")

    # New variable not in L2
    l2_vars = _extract_variables(l2_text)
    l3_vars = _extract_variables(text)
    new_vars = l3_vars - l2_vars
    # Exclude common temporary/helper variables
    new_vars -= {"solve", "count", "equations", "sample", "space", "favorable", "result", "ans", "tmp", "temp"}
    if new_vars:
        result.add_warning("l3_new_variable_not_in_l2")
        result.details["new_variables"] = sorted(new_vars)

    if text.count("=") >= 1 and "return" in text.lower():
        returned = text.lower().split("return", 1)[-1].strip()
        if returned in {"", ".", ";"}:
            result.add_error("l3_empty_return_target")

    return result


# ---------------------------------------------------------------------------
# Record annotation
# ---------------------------------------------------------------------------
def annotate_c_v2_record(record: Dict[str, Any]) -> Dict[str, Any]:
    """Attach C-v2 quality results to a transformation record."""
    problem_text = str(record.get("original_text", ""))
    c_v2 = record.get("c_v2", {})
    l1 = c_v2.get("l1", {})
    l2 = c_v2.get("l2", {})
    l3 = c_v2.get("l3", {})

    q1 = check_l1(problem_text, l1)
    q2 = check_l2(problem_text, str(l1.get("text", "")), l2)
    q3 = check_l3(str(l2.get("text", "")), l3)
    quality = {
        "l1": q1.to_dict(),
        "l2": q2.to_dict(),
        "l3": q3.to_dict(),
        "valid_all": q1.valid and q2.valid and q3.valid,
        "score_mean": round((q1.score + q2.score + q3.score) / 3, 2),
    }
    record["quality"] = quality
    return record


__all__ = [
    "C2QualityResult",
    "annotate_c_v2_record",
    "check_l1",
    "check_l2",
    "check_l3",
    "extract_numbers",
    "missing_numbers",
]
