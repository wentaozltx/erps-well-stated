"""D rule gates (from D-Challenge d_common.run_d_gates). Surface checks only."""
from __future__ import annotations
import re
from typing import Any, Dict, List

def _is_mcq_ground_truth(gt: str) -> bool:
    """单字母 MCQ 答案，如 (C) / C / c。"""
    s = gt.strip().strip("()[]'\"")
    return len(s) == 1 and s.upper() in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"



def _gt_appears_as_answer_leak(text: str, gt: str) -> bool:
    """判断 ground_truth 是否像「泄露答案」，而非选项标签/题干数字。"""
    if not gt or not text:
        return False
    gt_clean = gt.strip().strip("()[]'\"")
    gt_lower = gt_clean.lower()
    text_lower = text.lower()

    if gt_lower in ("yes", "no", "true", "false", "valid", "invalid"):
        return gt_lower in text_lower

    if _is_mcq_ground_truth(gt):
        # 选项行里的 (a)/(b)/... 不算泄露
        if re.search(rf"\([{gt_clean.lower()}]\)", text_lower):
            return False
        if re.search(rf"\boption\s*\(?{gt_clean.lower()}\)?\b", text_lower):
            return False
        # 独立出现的最终答案才算泄露
        return bool(re.search(rf"(?:answer|correct|final)\s*(?:is|:)?\s*\(?{gt_clean.lower()}\)?\b", text_lower))

    # 短数字：必须是独立 token，避免 "12 apples" 误伤 gt=12
    if gt_clean.isdigit() and len(gt_clean) <= 4:
        return bool(re.search(rf"\b{re.escape(gt_clean)}\b", text_lower))

    if len(gt_lower) >= 2 and gt_lower in text_lower:
        return True
    return False



def _math_numbers_preserved(orig: str, text: str) -> tuple[bool, List[str]]:
  missing: List[str] = []
  orig_nums = set(re.findall(r"\d[\d,]*", orig))
  for num in orig_nums:
      bare = num.replace(",", "")
      if num not in text and bare not in text:
          missing.append(num)
  return len(missing) == 0, missing



def run_d_gates(record: Dict[str, Any], d_block: Dict[str, Any]) -> Dict[str, Any]:
    """轻量 D gate（规则级，非 LLM judge）。"""
    flags = {
        "non_empty_text": bool(str(d_block.get("transformed_text", "")).strip()),
        "has_subproblems": len(d_block.get("sub_problems") or []) >= 1,
        "no_answer_leakage": True,
        "covers_original_length": True,
        "numbers_preserved": True,
        "n200_numbered_format": True,
        "logic_style_format": True,
    }
    reasons: List[str] = []
    text = str(d_block.get("transformed_text", ""))
    gt = str(record.get("ground_truth", "")).strip()
    if _gt_appears_as_answer_leak(text, gt):
        flags["no_answer_leakage"] = False
        reasons.append("possible_gt_substring_leak")
    orig = str(record.get("original_text", ""))
    if orig and len(text) < max(20, int(len(orig) * 0.15)):
        flags["covers_original_length"] = False
        reasons.append("transformed_too_short")
    if record.get("domain") == "math":
        ok_nums, missing = _math_numbers_preserved(orig, text)
        if not ok_nums:
            flags["numbers_preserved"] = False
            reasons.append(f"missing_numbers:{','.join(missing[:5])}")
        policy = str(d_block.get("policy_id", ""))
        if policy == "math_logic_style_v0.6":
            if "Answer step by step:" not in text:
                flags["logic_style_format"] = False
                reasons.append("missing_answer_step_by_step")
            if not re.search(r"Finally,\s+state", text, re.IGNORECASE):
                flags["logic_style_format"] = False
                reasons.append("missing_finally_state")
            flags["n200_numbered_format"] = True
        else:
            if "Answer the following questions step by step:" not in text:
                flags["n200_numbered_format"] = False
                reasons.append("missing_numbered_header")
            flags["logic_style_format"] = True
    passed = all(flags.values())
    return {"pass": passed, "flags": flags, "reasons": reasons}



