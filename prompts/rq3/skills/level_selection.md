# C level selection

C is also a **two-step** decision. Do not stop at "pick C".

## Step 1 — Operator (see `SKILL.md`)

Decide **whether** the problem should use **C** at all (vs Orig / D / TR).

C is **narrow**: mainly **logic Explanation (5)** with **long, narrative-heavy** stems. Not for code; not for logic Causality/Verification (use **TR**).

## Step 2 — Level (this file)

If operator = **C**, you must set `c_level` ∈ {**l1**, **l2**, **l3**}. Downstream Stage3 generates a different prompt per level.

| JSON field | Meaning |
|------------|---------|
| `inferred_source_type` | Usually **5** (Explanation) when C is chosen |
| `c_level` | How aggressively to formalize: l1 < l2 < l3 |

## What each level does

| Level | Name | Use when | Output shape |
|-------|------|----------|--------------|
| **l1** | proposition_text | Long story/argument; question is simple once fluff is removed | Clean NL restatement; keep facts, numbers, **(A)–(E)** options |
| **l2** | relation_model | Default when entities/relations must stay explicit | Entities + relations/constraints + target |
| **l3** | logic_skeleton | Rare: formal skeleton fits and **won't drop MCQ options** | Entities + rules + target (no full solution) |

**Code domain** uses the same three names but C is **not recommended** for code — use TR or Orig.

## Quick defaults (domain × situation)

| Domain | Situation | `c_level` |
|--------|-----------|-----------|
| logic | Long passage + explain-why / attribution; options preserved | **l1** |
| logic | Explanation but many entities/relations implicit | **l2** |
| logic | Design (9) with verbose narrative (only if SKILL says C) | **l1** or **l2** |
| logic | Has (A)–(E) MCQ — never **l3** unless options survive | **l1** preferred |
| math | Exceptionally noisy wording, simple underlying math | **l2** (rare; prefer TR) |
| code | — | **do not use C** |

## Decision procedure

1. Confirm operator = **C** from `SKILL.md` (not causal/verify/code by keyword).
2. Set `inferred_source_type` (typically **5** Explanation).
3. Choose level:
   - Stem **> ~3 sentences** of story/argument → **l1**
   - Shorter but relations unclear → **l2**
   - **l3** only if skeleton is obvious **and** MCQ options remain intact
4. If unsure between l1/l2 → **l1** (safer for narrative stripping).
5. If problem is short and already structured → **Orig**, not C.

## What NOT to do

- Do not emit `operator=C` with `c_level=null` — invalid for pipeline.
- Do not use **l3** on code (old misaligned prior).
- Do not use **l3** on logic MCQs — risks losing (A)–(E).
- Do not pick C for logic **Causality (6)** or **Verification (10)** — heatmap favors **TR**.
