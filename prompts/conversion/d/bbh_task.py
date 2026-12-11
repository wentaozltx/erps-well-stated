"""BBH task id helper used by d_prompts."""
from __future__ import annotations

def get_bbh_task(original_dataset_id: str) -> str:
    oid = str(original_dataset_id or "")
    m = re.match(r"bbh_([^_]+(?:_[^_]+)*)_\d+", oid)
    if m:
        return m.group(1)
    if oid.startswith("bbh_"):
        parts = oid.split("_")
        if len(parts) >= 3:
            return "_".join(parts[1:-1])
    return "unknown"


