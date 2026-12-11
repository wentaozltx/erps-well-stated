# Code domain routing cues

Code is **TR-strong** on every heatmap row: type reduction (e.g. Design→Verification, Verification→Computation) beats C and D.

## Domain default

- Default operator: **TR**.
- **Orig** when the spec is already a tight function signature + docstring with no ambiguity.
- **D** only for genuinely multi-module planning outlines — still secondary to **TR**.
- **Do not use C** as the default for code; formal specs do not need “narrative stripping”.

## Type → operator (heatmap)

| Signal in text | Inferred type | Operator |
|----------------|---------------|----------|
| Implement / write function / return … | Design (9) or Computation (4) | **TR** |
| Check whether / validate / assert | Verification (10) | **TR** |
| Optimize / minimize runtime / best algorithm | Optimization (7) | **TR** |
| Search / find in structure | Search (2) | **TR** |
| One-liner, clear contract | — | **Orig** |

## Operator hints

- **TR**: common reframings — Design→Verification (test view), Verification→Computation (explicit algorithm).
- **D**: planning steps only; never emit full solution code in decomposition.
- Never leak hidden tests into reformulation.

## Avoid

- **Do not** choose **C-L3** or “code skeleton” **C** — that was a misaligned prior; heatmap favors **TR** for all code types.
- **Do not** treat “function with I/O” as a reason to pick **C**.
