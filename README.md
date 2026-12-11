# erps-well-stated

Supporting release for **A Problem Well Stated Is Half Solved: How Reformulation Helps LLM Problem Solving** (AAAI 2027).

**Paper:** https://arxiv.org/abs/2611.14997 (AAAI 2027)  
**Repository:** https://github.com/wentaozltx/erps-well-stated  
**License:** MIT for code and project docs (`LICENSE`). Benchmark problem text remains under upstream terms (GSM8K, GSM-HARD, MATH500, BBH, LogiQA, HumanEval, MBPP-sanitized).

## Contents

| Path | Description |
|---|---|
| `gold/` | Train manifest (**1064**), coverage summary, split note |
| `rewrites/train/` | Frozen Concept Reduction (C), Decomposition (D), Typed Reformulation (TR) |
| `audits/train_legality_240/` | Dual human legality labels (κ≈0.72) |
| `prompts/conversion/` | C / D / TR generation templates |
| `code/gates/` | Offline rule screens |
| `code/solver/solver_config.py` | Solver presets (configuration only) |
| `supplement5/` | Five Planning fills (`gold_2001`–`gold_2005`) and id mapping |

Train coverage: **1064** C/D rows and **8512** TR paths (8 outgoing targets per item among types 2–10). Five Planning fills are marked `supplement: true`.

Generation templates are provided under `prompts/conversion/`.

## Data layout

- **Join key:** `gold_id` (e.g. `gold_0001`). Upstream id is `problem_id`.
- **C:** `levels.l1|l2|l3.text`; ids `gold_id::C` / `::C::l1`…
- **D:** `d_v1.transformed_text`; id `gold_id::D::v1`
- **TR:** one row per path `S→T`; id `gold_id::TR::S→T`

Details: [`docs/FIELDS.md`](docs/FIELDS.md).  
In `audits/…/master_key.csv`, the column named `problem_id` stores the **`gold_id`**.

## Quality flags

| Goal | Keep rows where |
|---|---|
| Usable D text | `generation_failed == false` |
| D rule-ok (**experiment**) | `rule_gate_pass == true` |
| D rule-ok (**release recheck**) | `release_rule_gate_pass == true` |
| TR path rule-ok | `validation_passed == true` |
| Human legality (sample) | `audits/train_legality_240` |

```python
import json

def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]

D = load("rewrites/train/train_decomposition.jsonl")
TR = load("rewrites/train/train_typed_reformulation.jsonl")

d_exp = [r for r in D if r.get("rule_gate_pass") is True]
tr_ok = [r for r in TR if r.get("validation_passed") is True]
```

```bash
python code/check_release_gates.py
```
