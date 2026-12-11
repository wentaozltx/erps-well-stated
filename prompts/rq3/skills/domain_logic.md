# Logic domain routing cues

Logic is the **D-strong** domain: decomposition exposes options, constraints, and search structure. Use **C** only to remove narrative noise on Explanation-heavy stems. Use **TR** for causal, verification, and planning reframing.

## Domain default

- Unsure of type but see **(A)–(E) options**, “which of the following”, ordering, or multi-hop deduction → **D**.
- Unsure but stem is **long story / argument / explain-why** with little formal structure → infer Explanation (5) → **C** (usually **l1**).
- Unsure but **causal judgement**, **counterfactual**, **did X cause Y** → infer Causality (6) → **TR** (not C).
- Unsure but **valid/invalid**, **fallacy**, **must be true**, **deductive** → infer Verification (10) → **TR** (not C).

## Type → operator (heatmap)

| Signal in text | Inferred type | Operator |
|----------------|---------------|----------|
| Find/locate/identify under constraints; “which option” | Search (2) | **D** |
| Partition, categorize, rank options (A)–(E) | Classification (3) | **D** |
| Numeric estimate embedded in logic puzzle | Estimation (4) | **D** |
| Long passage + “explain why” / attribution / interpret phenomenon | Explanation (5) | **C** |
| Causation, intervention, counterfactual, “did … intentionally” | Causality (6) | **TR** |
| Best choice under constraints (rare in logic) | Optimization (7) | **TR** |
| Order steps, sequencing, temporal plan | Planning (8) | **TR** |
| Construct / synthesize under spec (verbose narrative) | Design (9) | **C** if verbose; else **TR** |
| Prove, verify, check validity, formal fallacy | Verification (10) | **TR** |

## Operator hints

- **D**: preserve all (A)–(E) options; do not solve in the decomposition.
- **C**: only for **narrative stripping** on Explanation (5); keep entities, options, and relations. Avoid C on short MCQs.
- **TR**: pick target via `tr_target_routing.md`; common logic wins: Causality→Verification, Verification→Computation.

## Avoid

- **Do not** map “argument weakening/strengthening” automatically to **C** — if options are present, prefer **D**; if validity check, prefer **TR**.
- **Do not** map “causal” wording to **C** — heatmap says **TR** for logic Causality.
- **Do not** use **C-L3** on logic MCQs (risks losing option structure).
