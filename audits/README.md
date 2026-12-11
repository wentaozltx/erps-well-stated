# Audits

`train_legality_240/`: dual human legality audit used for Table-style legality rates (240 Train rewrites; round-2 merged labels, κ≈0.72).

Test Active-50 audit is **not** included in this RQ1 pack.

## Join key (important)

In `master_key.csv` / `master_items_slim.jsonl`, the column named `problem_id` actually stores the **`gold_id`** (e.g. `gold_1220`), not the upstream benchmark id.

To recover the audited rewrite text from this pack:

| family | join |
|---|---|
| C | `gold_id` + `level_or_path` ∈ {`L1`,`L2`,`L3`} → `rewrites/train/train_concept_reduction.jsonl` → `levels[l1\|l2\|l3].text` |
| D | `gold_id` → `train_decomposition.jsonl` → `d_v1.transformed_text` |
| TR | `gold_id` + `level_or_path` (e.g. `4→3`) → `train_typed_reformulation.jsonl` → matching `transformation_path` |

Labels join on `sample_id` (`M14-***`). This folder ships **labels + keys**, not a second copy of rewrite texts.
