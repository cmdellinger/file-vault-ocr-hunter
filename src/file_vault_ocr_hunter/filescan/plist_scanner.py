"""Scanner for plist files that may contain CoreStorage/FileVault metadata."""

from __future__ import annotations

import plistlib
from pathlib import Path

from ..patterns.matcher import find_recovery_keys


def _search_value(value, depth: int = 0) -> list[str]:
    """Recursively search a plist value for recovery key patterns."""
    if depth > 10:
        return []

    matches = []
    if isinstance(value, str):
        found = find_recovery_keys(value, relaxed=True)
        matches.extend(m["matched_text"] for m in found)
    elif isinstance(value, dict):
        for v in value.values():
            matches.extend(_search_value(v, depth + 1))
    elif isinstance(value, (list, tuple)):
        for item in value:
            matches.extend(_search_value(item, depth + 1))
    return matches


def scan_plist(filepath: Path) -> dict | None:
    """Parse a plist file and search for recovery key data.

    Returns a result dict if anything interesting is found, else None.
    """
    try:
        with open(filepath, "rb") as f:
            data = plistlib.load(f)
    except Exception:
        return None

    key_matches = _search_value(data)

    # Also check for CoreStorage-related keys in the plist
    interesting_keys = []
    if isinstance(data, dict):
        cs_keywords = [
            "corestorage", "filevault", "recovery", "encrypt",
            "lvf", "lvg", "logical volume",
        ]
        for key in data:
            if any(kw in key.lower() for kw in cs_keywords):
                interesting_keys.append(key)

    if key_matches or interesting_keys:
        return {
            "path": str(filepath),
            "type": "plist",
            "key_matches": key_matches,
            "interesting_keys": interesting_keys,
        }
    return None
