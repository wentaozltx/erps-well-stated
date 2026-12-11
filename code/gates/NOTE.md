# Gate provenance

| Module | Release field |
|---|---|
| `d_gates.py` | `release_rule_gate_pass` / `d_v1.release_gate` |
| `tr_validate.py` | `validation_passed` |
| `c_math_gates.py` | optional C math shape checks (no pass column on C export) |

D also keeps `rule_gate_pass` / `d_v1.gate` from the original experiment screen.  
`python code/check_release_gates.py` compares recomputation to the **release** fields above.
