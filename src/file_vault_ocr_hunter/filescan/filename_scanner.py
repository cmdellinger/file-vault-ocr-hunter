"""Scanner for filenames that suggest key storage."""

from __future__ import annotations

from pathlib import Path

_FILENAME_KEYWORDS = [
    "recovery", "filevault", "key", "encrypt", "vault",
    "corestorage", "backup", "screenshot", "password",
    "secret", "unlock", "crypto",
]


def scan_filenames(paths: list[Path]) -> list[dict]:
    """Return files whose names contain suspicious keywords."""
    matches = []
    for p in paths:
        name_lower = p.stem.lower()
        matched_keywords = [kw for kw in _FILENAME_KEYWORDS if kw in name_lower]
        if matched_keywords:
            matches.append({
                "path": str(p),
                "type": "filename",
                "matched_keywords": matched_keywords,
            })
    return matches
