#!/usr/bin/env python3
"""Re-run D/TR rule gates on the released Train rewrite JSONL (offline, no API).

Compares recomputation to the *release* fields:
  D  -> release_rule_gate_pass
  TR -> validation_passed
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from gates.d_gates import run_d_gates
from gates.tr_validate import validate_transformation_quality


def load_jsonl(path: Path):
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--limit-tr", type=int, default=0)
    args = ap.parse_args()
    root: Path = args.root

    d_pass = d_fail = d_mismatch = 0
    for row in load_jsonl(root / "rewrites/train/train_decomposition.jsonl"):
        d = row.get("d_v1") or {}
        gate = run_d_gates(row, d)
        want = row.get("release_rule_gate_pass")
        if want is None and isinstance(d.get("release_gate"), dict):
            want = d["release_gate"].get("pass")
        if want is not None and bool(want) != bool(gate["pass"]):
            d_mismatch += 1
        if gate["pass"]:
            d_pass += 1
        else:
            d_fail += 1

    tr_pass = tr_fail = tr_mismatch = 0
    for i, row in enumerate(load_jsonl(root / "rewrites/train/train_typed_reformulation.jsonl")):
        if args.limit_tr and i >= args.limit_tr:
            break
        path = row.get("path") or row.get("transformation_path") or ""
        ok, _ = validate_transformation_quality(
            row.get("original_text") or "",
            row.get("transformed_text") or "",
            path,
            row.get("ground_truth") or row.get("answer_text"),
        )
        want = row.get("validation_passed")
        if want is not None and bool(want) != bool(ok):
            tr_mismatch += 1
        if ok:
            tr_pass += 1
        else:
            tr_fail += 1

    print(
        json.dumps(
            {
                "d": {
                    "pass": d_pass,
                    "fail": d_fail,
                    "flag_mismatch_vs_release_rule_gate_pass": d_mismatch,
                },
                "tr": {
                    "pass": tr_pass,
                    "fail": tr_fail,
                    "flag_mismatch_vs_validation_passed": tr_mismatch,
                    "limited": bool(args.limit_tr),
                },
            },
            indent=2,
        )
    )
    return 0 if d_mismatch == 0 and tr_mismatch == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
