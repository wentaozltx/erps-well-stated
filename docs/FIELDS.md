# Field reference (RQ1 Train rewrites)

| Notion | Meaning | Where |
|---|---|---|
| **Generated** | A rewrite text exists | C `levels.*.text`; D `d_v1.transformed_text`; TR `transformed_text` |
| **Rule-passed (experiment)** | Automatic screen used in the original freeze | D `rule_gate_pass`; TR `validation_passed` |
| **Rule-passed (release recheck)** | Recomputed by the shipped gate code | D `release_rule_gate_pass` |
| **Audit-legal** | Human dual review (sample) | `audits/train_legality_240` |

## Shared

| Field | Meaning |
|---|---|
| `gold_id` | Stable Train id |
| `problem_id` | Upstream benchmark id |
| `dataset` / `domain` / `source_type` | Gold taxonomy |
| `original_text` | Source statement (on rewrite rows) |
| `ground_truth` | Reference answer when available (often empty for code) |
| `rewrite_id` | `::C` / `::D::v1` / `::TR::S→T` |
| `supplement` | `true` on five Planning fills in the manifest |

## D-only

| Field | Meaning |
|---|---|
| `generation_failed` | Hard generator failure / empty text |
| `rule_gate_pass` | Original experiment rule screen (`d_v1.gate.pass`) |
| `release_rule_gate_pass` | Recheck with shipped `code/gates/d_gates.py` (`d_v1.release_gate.pass`) |
| `d_status` | `ok` / `ok_gate_warn` relative to the **experiment** rule screen |

## TR-only

| Field | Meaning |
|---|---|
| `transformation_path` | e.g. `5→2` |
| `validation_passed` | Rule screen from shipped `code/gates/tr_validate.py` |
| `validation_violations` | Reasons when false |
| `retries_exhausted` | Recorded when retries were exhausted at freeze time |

## Filters

```text
Usable D text:           generation_failed == false
Experiment D rule-ok:   rule_gate_pass == true
Release D rule-ok:      release_rule_gate_pass == true
TR rule-ok path:        validation_passed == true
```

```python
import json

def load(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]

D = load("rewrites/train/train_decomposition.jsonl")
experiment_ok = [r for r in D if r.get("rule_gate_pass") is True]
release_ok = [r for r in D if r.get("release_rule_gate_pass") is True]
```
