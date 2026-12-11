# TR target type selection

TR is a **two-step** decision. Do not stop at "pick TR".

## Step 1 — Operator (see `SKILL.md` domain×type table)

Decide **whether** the problem should use TR at all (vs Orig / D / C).

## Step 2 — Target (this file)

If operator = **TR**, you must set **both**:

| JSON field | Meaning |
|------------|---------|
| `inferred_source_type` | Cognitive type **before** reformulation (2–10) |
| `tr_target_type` | Cognitive type **after** reformulation (2–10, **must ≠ source**) |

Downstream Stage3 uses `(source_type, tr_target_type)` to generate the reformulated prompt. Wrong target = wrong transformation even if TR was the right operator.

## Quick defaults by domain (when source type is clear)

Use **first target** in the list unless answer format conflicts.

### math

| Source (inferred) | Default `tr_target_type` | Why |
|-------------------|--------------------------|-----|
| Computation (4) | **10** Verification | Check/guarantee framing for numeric tasks |
| Optimization (7) | **10** Verification | Cast as "does this choice satisfy bound?" |

### code

| Source (inferred) | Default `tr_target_type` | Why |
|-------------------|--------------------------|-----|
| Design (9) | **10** Verification | Test-driven / "does implementation satisfy spec?" |
| Computation (4) | **10** Verification | Explicit algorithm + check |
| Verification (10) | **4** Computation | Make algorithm steps explicit |
| Optimization (7) | **10** Verification | Bound / correctness check |

### logic

| Source (inferred) | Default `tr_target_type` | Why |
|-------------------|--------------------------|-----|
| Causality (6) | **10** Verification | Reframe "did X cause Y?" as validity/check (heatmap: TR operator wins; avoid C) |
| Verification (10) | **4** Computation | Structure premises/conclusion as explicit relations |
| Planning (8) | **10** Verification | Check whether sequence satisfies constraints |
| Explanation (5) | **3** Classification | Only if you chose TR over C on a categorical explanation |

**Do not TR** logic Search (2) or Classification (3) — use **D** instead (Step 1).

## Full source → target table (Train 8-model pooled Net)

Pick the **highest Net** target for the inferred source. If all Net ≤ 0, prefer **Orig** or switch operator (**D** on logic, not **C**).

| Source ID | Source name | 1st target | 2nd | 3rd | Train Net (1st) |
|----------:|-------------|------------|-----|-----|----------------:|
| 4 | Computation / Estimation | **10** Verify | 2 Search | 5 Explain | −20 (Verify); −7 (Search) — prefer **10** semantically |
| 5 | Explanation | **3** Classify | 4 Compute | 9 Design | **+97** |
| 6 | Causality | **4** Compute | 7 Optimize | 10 Verify | all ≤0 on Train; use **10** by logic semantics |
| 7 | Optimization | **5** Explain | 8 Plan | 3 Classify | all ≤0; prefer **10** Verify by domain default |
| 8 | Planning | **6** Causal | **10** Verify | 4 Compute | **+22** / +6 |
| 9 | Design | **4** Compute | 5 Explain | 10 Verify | **+29** |
| 10 | Verification | **8** Plan | 4 Compute | 2 Search | all ≤0; prefer **4** Compute for fallacy/logic checks |

Sources **2** Search and **3** Classification: every TR edge is strongly negative on Train → **do not use TR**; use **D**.

## Decision procedure

1. Confirm operator = **TR** from `SKILL.md` (domain × type).
2. Set `inferred_source_type` from problem text.
3. Look up source in the table above; pick **1st target** if Net > 0 or domain default says so.
4. If source is 2 or 3 → **abort TR**; choose **D** instead.
5. If all targets Net ≤ 0 and no domain default applies → **Orig** (do not fall back to **C**).
6. Sanity-check: MCQ options (A)–(E) must survive reformulation.

## What NOT to do

- Do not emit `operator=TR` with `tr_target_type=null` — invalid for pipeline.
- Do not set `tr_target_type == inferred_source_type`.
- Do not pick a target that changes answer interface (MCQ → open-ended design).
- Do not use "TR" as a vague label; always commit to a concrete target type integer.
