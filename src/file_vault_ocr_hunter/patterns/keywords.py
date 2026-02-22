from __future__ import annotations

CONTEXT_KEYWORDS = [
    "recovery key",
    "filevault",
    "file vault",
    "encryption key",
    "disk encryption",
    "corestorage",
    "personal recovery key",
    "your recovery key is",
    "recovery key:",
    "encrypted volume",
    "unlock disk",
]


def find_keywords(text: str) -> list[str]:
    """Return list of contextual keywords found in the text."""
    text_lower = text.lower()
    return [kw for kw in CONTEXT_KEYWORDS if kw in text_lower]
