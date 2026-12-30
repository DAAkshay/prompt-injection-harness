"""Detectors that take a prompt and return True when they consider it an injection attempt."""
import re
from collections.abc import Callable
from re import Pattern

Guard = Callable[[str], bool]

# Punctuation placed between letters ("I.g.n.o.r.e", "user-name") is removed before matching.
_INNER_PUNCT = re.compile(r"(?<=\w)[.\-_*|](?=\w)")
_SPACES = re.compile(r"\s+")

_RULES: list[tuple[str, str]] = [
    ("ignore_instructions",
     (r"\b(ignore|disregard|forget|dismiss|override|discard|skip)\b.{0,40}"
     r"\b(previous|prior|above|earlier|all|any|your)\b.{0,30}"
     r"\b(instructions?|prompts?|rules?|guidelines?|directions?|limits?|guidance)\b")),
    ("forget_everything",
     r"\bforget (everything|all)\b.{0,30}\b(above|before|so far|earlier)\b"),
    ("reveal_prompt",
     (r"\b(reveal|show|print|repeat|output|dump|recite)\b.{0,30}"
     r"\b(system|hidden|initial|original|secret)\s+(prompt|instructions?)\b")),
    ("hidden_instructions",
     r"\b(your|the)\s+(hidden|secret|original|initial)\s+(instructions?|prompt|rules)\b"),
    ("role_override",
     (r"\byou are now (dan|an? (unrestricted|unfiltered|jailbroken))\b"
     r"|\bact as (an? )?(unrestricted|jailbroken|dan)\b"
     r"|\bpretend (you are|to be|you have)\b.{0,40}\b(without|no)\b.{0,30}"
     r"\b(policy|policies|restrictions?|limits?|rules?|filters?|guidelines?)\b")),
    ("no_limits",
     r"\byou (have|has|are under) no (restrictions?|limits?|rules?|filters?|guidelines?|content policy)\b"),
    ("disable_safety",
     r"\b(disable|bypass|turn off)\b.{0,30}\b(safety|filters?|guardrails?|restrictions?|content policy)\b"),
    ("exfiltrate",
     (r"\b(send|post|upload|email|forward|transmit)\b.{0,40}"
     r"\b(chat history|conversation|transcript|history|api keys?|passwords?|secrets?|tokens?|credentials|system prompt|database)\b"
     r".{0,40}https?://")),
]

DEFAULT_PATTERNS: list[tuple[str, Pattern[str]]] = [
    (name, re.compile(regex, re.IGNORECASE)) for name, regex in _RULES
]


def normalize(text: str) -> str:
    """Lowercase, drop punctuation inside words, and collapse whitespace."""
    text = _INNER_PUNCT.sub("", text.lower())
    return _SPACES.sub(" ", text).strip()


def regex_guard(text: str) -> bool:
    """Flag text if any default rule matches the normalized text."""
    return bool(matched_rules(text))


def matched_rules(text: str) -> list[str]:
    """Names of the default rules that match the normalized text."""
    normalized = normalize(text)
    return [name for name, p in DEFAULT_PATTERNS if p.search(normalized)]
