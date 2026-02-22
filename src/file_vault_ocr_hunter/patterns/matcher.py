from __future__ import annotations

import re

# Strict FileVault 2 recovery key: XXXX-XXXX-XXXX-XXXX-XXXX-XXXX
# 6 groups of 4 uppercase alphanumeric characters separated by hyphens
STRICT_PATTERN = re.compile(
    r"\b([A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4})\b"
)

# Relaxed patterns to handle common OCR errors
RELAXED_PATTERNS = [
    # Case-insensitive version (OCR may produce lowercase)
    re.compile(
        r"\b([A-Za-z0-9]{4}-[A-Za-z0-9]{4}-[A-Za-z0-9]{4}-"
        r"[A-Za-z0-9]{4}-[A-Za-z0-9]{4}-[A-Za-z0-9]{4})\b"
    ),
    # OCR may read hyphens as spaces, en-dashes, em-dashes, periods, or drop them
    re.compile(
        r"\b([A-Z0-9]{4})[\s\-\u2013\u2014\.]+([A-Z0-9]{4})[\s\-\u2013\u2014\.]+"
        r"([A-Z0-9]{4})[\s\-\u2013\u2014\.]+([A-Z0-9]{4})[\s\-\u2013\u2014\.]+"
        r"([A-Z0-9]{4})[\s\-\u2013\u2014\.]+([A-Z0-9]{4})\b",
        re.IGNORECASE,
    ),
    # Very relaxed: any 6 groups of 4 word-chars with separators
    # Catches OCR confusions like 0/O, 1/I/l, 5/S, 8/B
    re.compile(
        r"\b(\w{4})[\s\-\u2013\u2014\.]+(\w{4})[\s\-\u2013\u2014\.]+"
        r"(\w{4})[\s\-\u2013\u2014\.]+(\w{4})[\s\-\u2013\u2014\.]+"
        r"(\w{4})[\s\-\u2013\u2014\.]+(\w{4})\b"
    ),
]


def find_recovery_keys(text: str, relaxed: bool = False) -> list[dict]:
    """Search text for FileVault 2 recovery key patterns.

    Returns list of match dicts with keys: pattern, matched_text, confidence_level.
    """
    matches = []
    seen = set()

    # Always try strict pattern first
    for m in STRICT_PATTERN.finditer(text):
        key_text = m.group(0)
        if key_text not in seen:
            seen.add(key_text)
            matches.append({
                "pattern": "strict",
                "matched_text": key_text,
                "confidence_level": "high",
            })

    if relaxed:
        for i, pattern in enumerate(RELAXED_PATTERNS):
            for m in pattern.finditer(text):
                groups = m.groups()
                if len(groups) > 1:
                    key_text = "-".join(groups)
                else:
                    key_text = m.group(0)
                if key_text not in seen:
                    seen.add(key_text)
                    matches.append({
                        "pattern": f"relaxed_{i}",
                        "matched_text": key_text,
                        "confidence_level": "medium" if i < 2 else "low",
                    })

    return matches
