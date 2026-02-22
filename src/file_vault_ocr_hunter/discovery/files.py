from __future__ import annotations

import os
from pathlib import Path

from ..config import TEXT_EXTENSIONS, DOCUMENT_EXTENSIONS

_KEYCHAIN_EXTENSIONS = {".keychain", ".keychain-db"}

_FILENAME_KEYWORDS = [
    "recovery", "filevault", "key", "encrypt", "vault",
    "corestorage", "backup", "screenshot", "password",
    "secret", "unlock", "crypto",
]


def discover_interesting_files(scan_dir: Path) -> dict[str, list[Path]]:
    """Find non-image files that might contain the recovery key.

    Returns a dict categorized by type:
      plist: .plist files (CoreStorage metadata)
      keychain: .keychain and .keychain-db files
      text: text files (.txt, .rtf, .md, .csv, .log, etc.)
      document: document files (.pdf, .doc, .docx, .pages)
      filename_match: files whose names suggest key storage
    """
    categories: dict[str, list[Path]] = {
        "plist": [],
        "keychain": [],
        "text": [],
        "document": [],
        "filename_match": [],
    }

    for root, _dirs, files in os.walk(scan_dir):
        for filename in files:
            filepath = Path(root) / filename
            ext = filepath.suffix.lower()
            name_lower = filepath.stem.lower()

            if ext == ".plist":
                categories["plist"].append(filepath)
            elif ext in _KEYCHAIN_EXTENSIONS:
                categories["keychain"].append(filepath)
            elif ext in TEXT_EXTENSIONS:
                categories["text"].append(filepath)
            elif ext in DOCUMENT_EXTENSIONS:
                categories["document"].append(filepath)

            # Check filename for keywords regardless of extension
            if any(kw in name_lower for kw in _FILENAME_KEYWORDS):
                categories["filename_match"].append(filepath)

    return categories
