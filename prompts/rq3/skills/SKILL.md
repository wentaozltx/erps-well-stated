# ERPS Routing Skills

> Train-derived heuristics for Router-Skill mode (`erps_router.py --mode skill`).
> Source: `figures2/source_type_heatmap.png` — domain × source-type × operator (7-model pooled Δpp).

## Purpose

These skills tell the router **which reformulation operator** (Orig / C / D / TR) tends to help, given **domain** and an **inferred cognitive type** (2–10). They mirror the paper heatmap.

**Important:** In Skill-LLM mode, these are **priors for the LLM router**, not hard rules. The LLM may output **Orig** when uncertain — that is correct behavior.

## Uncertainty → Orig (conversion-risk aware)

Every non-Orig path runs an extra LLM conversion before solving. Failed or low-quality conversion wastes the attempt.

| Situation | Recommended action |
|-----------|-------------------|
| confidence < 0.6 | **Orig** |
| Type inference ambiguous (keyword could map to multiple types) | **Orig** |
| Short stem, explicit answer format | **Orig** |
| MCQ options might be lost in C/TR | **Orig** or **D** (preserve options) |
| Code with tight function spec | **Orig** |
| Heatmap margin thin (e.g. Causality: TR +27.4 vs C +26.8) | **Orig** unless structure clearly fits |

**Risk ordering** (conversion complexity): TR ≈ C > D > Orig. Prefer fewer transforms when unsure.

## Domain-first coarse rule (read this first)

| Domain | Default bias | When to use **C** |
|--------|--------------|-------------------|
| **logic** | **D** for option-heavy / multi-constraint reasoning; **TR** for causal, verify, planning | Only when the stem is **long and narrative-heavy** (story, argument, attribution) and the core task is Explanation (5) — strip fluff before solving |
| **math** | **TR** | Rarely; only if a word problem is extremely verbose yet the math skeleton is simple (prefer TR or Orig otherwise) |
| **code** | **TR** | Almost never; code is already formal — prefer TR or Orig, not C |

**Mnemonic:** **D ≈ logic structure**, **TR ≈ math & code reframing**, **C ≈ cut narrative noise** (mainly logic Explanation).

## Decision workflow

1. Read `domain` (math | logic | code) and the full problem text.
2. If already clear and short → **Orig** (stop here).
3. Infer cognitive type (2–10); note confidence.
4. Look up **domain × inferred type** below for a **candidate** operator.
5. If confidence low or candidate mismatches the stem → **Orig** instead.
6. Set parameters only when operator ≠ Orig:
   - **C** → `c_level` (see `level_selection.md`)
   - **TR** → `inferred_source_type` + `tr_target_type` (see `tr_target_routing.md`)

## Operator selection: domain × inferred type (heatmap-aligned)

Recommendations follow pooled Δpp from the paper figure (`source_type_heatmap.md` Table 2).

### logic

| Inferred type | ID | Operator | Rationale (Train Δpp) |
|---------------|---:|----------|------------------------|
| Search / Identification | 2 | **D** | +17.0 vs +11.4 C, +6.6 TR |
| Structured Classification | 3 | **D** | +24.1 vs +13.3 C — options need explicit sub-steps |
| Computation / Estimation | 4 | **D** | +17.6 vs +11.7 C (logic domain only) |
| Explanation / Attribution | 5 | **C** | +38.7 — long narrative / “explain why”; strip noise (**l1** if very verbose) |
| Causality / Intervention | 6 | **TR** | +27.4 vs +26.8 C — do **not** default to C for “causation” wording |
| Optimization / Trade-off | 7 | **TR** | (sparse in heatmap; lean TR in logic) |
| Planning / Sequential Decision | 8 | **TR** | +39.7 vs +25.5 C |
| Design / Synthesis | 9 | **C** or **TR** | +44.4 C vs +38.7 TR — prefer **C** only if narrative-heavy; else **TR** |
| Verification / Validation | 10 | **TR** | +21.9 vs +20.0 C — formal checks, fallacies, validity |

### math

| Inferred type | ID | Operator | Rationale (Train Δpp) |
|---------------|---:|----------|------------------------|
| Computation / Estimation / Prediction | 4 | **TR** | +8.1 Δpp (Estimation row) |
| Optimization / Trade-off | 7 | **TR** | +14.2 Δpp |
| Others (2,3,5,6,8,9,10) | — | **TR** or **Orig** | Math heatmap rows are TR-dominant; use TR unless already minimal |

### code

| Inferred type | ID | Operator | Rationale (Train Δpp) |
|---------------|---:|----------|------------------------|
| All types (2–10) | — | **TR** | Every code row: TR beats C and D (+5.3 to +11.6 Δpp) |
| Simple one-liner with clear contract | — | **Orig** | No reformulation needed |

## When to stay with Orig

- Very short, single-step problems; answer interface already explicit.
- Code with a tight function spec and no hidden structure.
- **Low-confidence type inference** — prefer Orig over a wrong transform.
- Keyword hit but domain×type table does not clearly apply.
- Any reformulation risks dropping (A)–(E) options or test constraints.

## Three router modes (for paper)

| Mode | Who decides | Orig when unsure? |
|------|-------------|-------------------|
| **Zero** | LLM, no Train priors | Yes — LLM judgment only |
| **Skill-LLM** | LLM + skills (this file) | **Yes — LLM may override skills → Orig** |
| **Skill-Rule** | Deterministic domain×type table | Rule threshold only |

## Parameter selection

- **C level**: see `level_selection.md` (C is for narrative stripping, not code skeletons).
- **TR** requires **two fields**: `inferred_source_type` (before) + `tr_target_type` (after, ≠ source). See `tr_target_routing.md` — picking TR without a target is incomplete.

## What NOT to do

- Do **not** route by keywords alone (“because”, “causal”, “argument”) without checking domain + type table.
- Do **not** send **code** problems to **C** by default.
- Do **not** send **logic Causality** or **logic Verification** to **C** — heatmap favors **TR**.
- Do **not** assume gold source type; do **not** pick multiple operators.
