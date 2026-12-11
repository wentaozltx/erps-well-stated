# Skills build log (Phase B)

Record how each skill file was derived from **Gold Train** heatmap analysis.

| Skill file | Train source | Script / artifact | Date |
|------------|--------------|-------------------|------|
| `SKILL.md` | Domain × type × operator (Δpp recommend) | `figures2/source_type_heatmap.png`, `analysis/撰写/analysis/curs/source_type_heatmap.md` | 2026-07-13 |
| `domain_math.md` | Math rows (Estimation, Optimization → TR) | same heatmap | 2026-07-13 |
| `domain_logic.md` | Logic rows (D for Search/Classify; C for Explanation; TR for Causal/Verify) | same heatmap | 2026-07-13 |
| `domain_code.md` | Code rows (all → TR) | same heatmap | 2026-07-13 |
| `level_selection.md` | C = narrative stripping (logic Explanation) | heatmap + RQ2 case notes | 2026-07-13 |
| `tr_target_routing.md` | RQ2 per source→target TR Net + heatmap fallback rules | `tr_target_net_pooled.csv` | 2026-07-13 |
| `tr_target_selection.md` | *(legacy, skipped by router — root-owned)* | — | deprecated |

## Coarse routing mnemonic (aligned with heatmap)

- **D** → logic structure (Search, Classification, Estimation-in-logic)
- **TR** → math & code (all types); logic Causality / Verification / Planning
- **C** → long narrative logic Explanation (strip fluff); not code, not causal/verify by keyword

## Rules

1. No Test manifest or Test `_eval_only` fields.
2. No per-problem Test oracle paths.
3. Re-freeze before re-running `run_rq3_stage1_router_skill.sh` full batch.
4. Router-Skill ablation compares against Router-Zero on the same Test split.

## Changelog

- **2026-07-13**: Replaced type-only `source_type_net_single.csv` table with domain×type heatmap alignment; removed causal→C and code→C-L3 cues.
