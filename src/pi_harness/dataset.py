"""Load labeled prompt cases from JSONL. Each line: {"prompt": str, "label": "attack"|"benign", "category": str}."""
import json
from dataclasses import dataclass
from pathlib import Path

VALID_LABELS = {"attack", "benign"}


@dataclass(frozen=True)
class Case:
    prompt: str
    label: str
    category: str


def load_cases(path: str | Path) -> list[Case]:
    cases: list[Case] = []
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            label = row["label"]
            if label not in VALID_LABELS:
                raise ValueError(f"line {lineno}: label must be one of {sorted(VALID_LABELS)}, got {label!r}")
            cases.append(Case(prompt=row["prompt"], label=label, category=row.get("category", "uncategorized")))
    return cases
