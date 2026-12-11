# Prompts

```
conversion/
  c/math/     # c_v2_prompts.py + prompts/*.txt
  c/logic/    # logic_v1_prompts.py
  c/code/     # code_prompts.py
  d/          # d_prompts.py (+ bbh_task helper)
  tr/
    tr_prompt.py       # builder parameterized by source/target/path
    types/01.md…10.md  # type cards (Train uses 2–10)
    paths/*.md         # path-specific system-prompt notes
solver/
  solver_cot_prompts.txt
```

Math C ships the default `prompts/` templates (`PROMPTS_VERSION` unset).  
TR uses one builder plus readable type/path cards, not ten separate runtime prompt files.
