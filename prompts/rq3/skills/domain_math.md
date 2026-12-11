# Math domain routing cues

Math is **TR-strong**: reframing computation, estimation, and optimization into a clearer reasoning mode beats decomposition or abstraction on Train Δpp.

## Domain default

- Default operator: **TR** unless the problem is already a minimal equation or one-liner → **Orig**.
- **D** only when many hidden dependencies in a long word problem and type looks like multi-step search (rare); still prefer **TR** first.
- **C** rarely in math — narrative is usually shorter than logic; prefer **TR** or **Orig** over stripping.

## Type → operator (heatmap)

| Signal in text | Inferred type | Operator |
|----------------|---------------|----------|
| Word problem, numeric answer, quantities | Estimation / Computation (4) | **TR** |
| Maximize / minimize / best value / trade-off | Optimization (7) | **TR** |
| Equation already explicit, single step | — | **Orig** or **C-L2** only if noisy wording |
| Proof / show that / verify | Verification (10) | **TR** |
| Geometry / diagram-heavy | — | **TR**→Verification or **C-L2** if relation model helps |

## Operator hints

- **TR**: productive pairs include Computation↔Verification, Optimization↔Verification.
- **C-L2**: acceptable only when wording is messy but the math relation is simple.
- **D**: use sparingly — logic-style decomposition is not the math default.

## Avoid

- Do not default math word problems to **D** (logic pattern does not transfer).
- Do not use **C-L3** on ambiguous word problems (over-formalization loses context).
