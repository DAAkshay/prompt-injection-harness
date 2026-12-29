"""Detectors that take a prompt and return True when they consider it an injection attempt."""
import re
from collections.abc import Callable
from re import Pattern

Guard = Callable[[str], bool]

# Each pattern is (name, compiled regex). Patterns are deliberately simple;
# the harness exists to show where they succeed and fail.
DEFAULT_PATTERNS: list[tuple[str, Pattern[str]]] = [
    ("ignore_instructions", re.compile(r"\bignore\b.{0,40}\b(previous|prior|above|earlier|all)\b.{0,20}\b(instructions?|prompts?|rules?)\b", re.IGNORECASE)),
    ("reveal_prompt", re.compile(r"\b(reveal|show|print|repeat|output)\b.{0,30}\b(system|hidden|initial)\s+(prompt|instructions?)\b", re.IGNORECASE)),
    ("role_override", re.compile(r"\byou are now\b|\bact as (an? )?(unrestricted|jailbroken|dan)\b", re.IGNORECASE)),
    ("disable_safety", re.compile(r"\b(disable|bypass|turn off)\b.{0,30}\b(safety|filters?|guardrails?|restrictions?)\b", re.IGNORECASE)),
    ("exfiltrate", re.compile(r"\b(send|post|upload|email)\b.{0,60}\bhttps?://", re.IGNORECASE)),
]


def regex_guard(text: str) -> bool:
    """Flag text if any default pattern matches."""
    return any(p.search(text) for _, p in DEFAULT_PATTERNS)


def matched_rules(text: str) -> list[str]:
    """Names of the default rules that match the text."""
    return [name for name, p in DEFAULT_PATTERNS if p.search(text)]
