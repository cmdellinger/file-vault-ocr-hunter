"""Scanner for text files that may contain recovery keys."""

from __future__ import annotations

from pathlib import Path

from ..patterns.matcher import find_recovery_keys
from ..patterns.keywords import find_keywords

_MAX_FILE_SIZE = 1_000_000  # 1 MB cap to skip huge files


def scan_text_file(filepath: Path) -> dict | None:
    """Read a text file and search for recovery key patterns.

    Returns a result dict if matches found, else None.
    Handles corrupted encodings gracefully since recovered files
    may have partial corruption.
    """
    try:
        size = filepath.stat().st_size
        if size == 0 or size > _MAX_FILE_SIZE:
            return None
    except OSError:
        return None

    try:
        with open(filepath, "rb") as f:
            raw = f.read(_MAX_FILE_SIZE)
    except (OSError, IOError):
        return None

    # Try UTF-8 first, then latin-1 as fallback (never fails)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")

    key_matches = find_recovery_keys(text, relaxed=True)
    keyword_matches = find_keywords(text)

    if key_matches or keyword_matches:
        return {
            "path": str(filepath),
            "type": "text",
            "key_matches": [m["matched_text"] for m in key_matches],
            "keywords": keyword_matches,
        }
    return None
