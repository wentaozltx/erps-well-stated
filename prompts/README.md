# Prompts

## RQ1 conversion (primary)

```
conversion/
  c/math/     # c_v2_prompts.py + prompts/*.txt (default freeze templates)
  c/logic/    # logic_v1_prompts.py
  c/code/     # code_prompts.py
  d/          # d_prompts.py (+ bbh_task helper)
  tr/
    tr_prompt.py          # single runtime builder (parameterized by src/tgt/path)
    types/01.md…10.md     # human-readable type formats (Train uses 2–10)
    paths/*.md            # lab system-prompt overrides for a few path pairs
```

Math C historically has experimental `prompts_v4`…`v14` directories in the lab tree; this pack
ships the **default** `prompts/` used when `PROMPTS_VERSION` is unset.

TR is **not** ten separate prompt files at runtime: one builder + type/path cards for reading.

## Optional

- `solver/solver_cot_prompts.txt` — solver CoT if you reproduce Acc
- `rq3/` — Active/Blind router prompts & skills (**not required for RQ1**)
