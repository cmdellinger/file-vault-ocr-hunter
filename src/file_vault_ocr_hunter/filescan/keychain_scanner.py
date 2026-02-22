"""Detector for Keychain database files."""

from __future__ import annotations

from pathlib import Path


def scan_keychain(filepath: Path) -> dict | None:
    """Identify a keychain file and report its location.

    We cannot decrypt keychains programmatically, but we report them
    so the user can try manually with the macOS `security` command.
    """
    try:
        with open(filepath, "rb") as f:
            header = f.read(16)
    except (OSError, IOError):
        return None

    # Keychain files start with "kych" magic or SQLite header
    is_keychain = (
        filepath.suffix.lower() in {".keychain", ".keychain-db"}
        or header[:4] == b"kych"
        or (header[:6] == b"SQLite" and "keychain" in filepath.name.lower())
    )

    if is_keychain:
        return {
            "path": str(filepath),
            "type": "keychain",
            "note": (
                "Keychain file found. Try: "
                f"security dump-keychain \"{filepath}\" "
                "to inspect (may require password)."
            ),
        }
    return None
