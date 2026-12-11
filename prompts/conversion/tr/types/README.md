# TR type catalog (human-readable)

Runtime generation uses **one** builder: [`../tr_prompt.py`](../tr_prompt.py) → `create_type_transformation_prompt`.

These markdown files unpack the **type formats** that builder embeds, so RQ1 readers can browse Type 2–10 without digging through the long prompt string.

| File | Type | In Train 1064×8? |
|---|---|---|
| [`01.md`](01.md) | 1 Existence/Feasibility | taxonomy only |
| [`02.md`](02.md) | 2 Search/Identification | yes |
| [`03.md`](03.md) | 3 Structured Classification | yes |
| [`04.md`](04.md) | 4 Estimation/Prediction | yes |
| [`05.md`](05.md) | 5 Explanation/Attribution | yes |
| [`06.md`](06.md) | 6 Causality/Intervention | yes |
| [`07.md`](07.md) | 7 Optimization/Trade-off | yes |
| [`08.md`](08.md) | 8 Planning/Sequential Decision | yes |
| [`09.md`](09.md) | 9 Design/Synthesis | yes |
| [`10.md`](10.md) | 10 Verification/Validation | yes |
| [`11.md`](11.md) / [`12.md`](12.md) | 11–12 | taxonomy only |

## Dedicated path system prompts

Some `(source, target)` pairs also use a **system** prompt override in the lab transformer. Readable copies:

- [`../paths/02-to-01.md`](../paths/02-to-01.md) — `2→1` Search → Existence
- [`../paths/02-to-07.md`](../paths/02-to-07.md) — `2→7` Search → Optimization
- [`../paths/07-to-01.md`](../paths/07-to-01.md) — `7→1` Optimization → Existence
- [`../paths/07-to-02.md`](../paths/07-to-02.md) — `7→2` Optimization → Search
- [`../paths/09-to-01.md`](../paths/09-to-01.md) — `9→1` Design → Existence
- [`../paths/09-to-07.md`](../paths/09-to-07.md) — `9→7` Design → Optimization
- [`../paths/10-to-01.md`](../paths/10-to-01.md) — `10→1` Verification → Existence
- [`../paths/10-to-02.md`](../paths/10-to-02.md) — `10→2` Verification → Search
- [`../paths/10-to-07.md`](../paths/10-to-07.md) — `10→7` Verification → Optimization

All other Train paths rely on the shared user template only (generic system prompt).

## Note

Train TR is **single-hop among types 2–10** (8 outgoing per item). Multi-hop examples like `5→2→1` appear in the shared template as taxonomy illustrations; they are not rows in `rewrites/train/train_typed_reformulation.jsonl`.
