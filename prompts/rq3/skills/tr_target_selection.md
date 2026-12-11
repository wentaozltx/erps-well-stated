# TR target type selection

Use when the router chooses **TR (Typed Reformulation)**.

The target type must be an integer **2–10 and different from the inferred source type**. Choose a target whose framing reduces the reasoning burden while preserving the answer interface.

## Source-type → target-type preferences (Train-derived)

These are the target types that historically produced the most Wins−Losses for each source type across the pooled 8-model Train set. Use them as priors, not constraints.

| Source type | Preferred target types (best first) | Notes |
|---|---|---|
| Computation / Estimation (4) | Verification (10), Search (2), Explanation (5) | Reframe numeric tasks as checks or searches. |
| Optimization / Trade-off (7) | Search (2), Verification (10), Explanation (5) | Cast trade-offs as search for the best option or a guarantee. |
| Planning / Sequential Decision (8) | Causality (6), Verification (10), Computation (4) | Reframe sequencing as causal or checking tasks. |
| Design / Synthesis (9) | Computation (4), Verification (10), Explanation (5) | Reframe construction as computation or verification. |
| Verification / Validation (10) | Computation (4), Search (2), Planning (8) | Reframe proof/check as explicit computation or search. |
| Explanation / Attribution (5) | Classification (3), Computation (4), Design (9) | If the explanation maps to categories or equations. |

## What to avoid

- Do not transform Search (2) or Classification (3) problems via TR; use **D** instead.
- Do not pick a target type that conflicts with the answer format (e.g., do not turn a multiple-choice question into an open-ended design task).
- If no target clearly fits, fall back to **C** or **Orig** rather than forcing a weak TR.
