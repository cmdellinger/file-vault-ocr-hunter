from __future__ import annotations

import os
from pathlib import Path

# Magic byte signatures for common image formats
_MAGIC_SIGNATURES: list[tuple[bytes, int, str]] = [
    # (magic_bytes, offset, extension)
    (b"\xff\xd8\xff", 0, ".jpg"),
    (b"\x89PNG\r\n\x1a\n", 0, ".png"),
    (b"GIF87a", 0, ".gif"),
    (b"GIF89a", 0, ".gif"),
    (b"BM", 0, ".bmp"),
    (b"II\x2a\x00", 0, ".tiff"),   # Little-endian TIFF
    (b"MM\x00\x2a", 0, ".tiff"),   # Big-endian TIFF
]


def _identify_by_magic(filepath: Path) -> str | None:
    """Read first bytes of a file and identify its image type."""
    try:
        with open(filepath, "rb") as f:
            header = f.read(32)
    except (OSError, IOError):
        return None

    if len(header) < 4:
        return None

    for magic, offset, ext in _MAGIC_SIGNATURES:
        if header[offset:offset + len(magic)] == magic:
            return ext

    # WebP: starts with RIFF....WEBP
    if header[:4] == b"RIFF" and header[8:12] == b"WEBP":
        return ".webp"

    # HEIC/HEIF: look for ftyp box
    if b"ftyp" in header[:12]:
        if any(t in header for t in [b"heic", b"heix", b"mif1", b"heif"]):
            return ".heic"

    return None


def discover_images(
    scan_dir: Path,
    extensions: set[str],
    verbosity: int = 0,
) -> list[Path]:
    """Recursively find all image files by extension and magic bytes.

    Data Rescue may recover images with incorrect or missing extensions,
    so we also check file headers (magic bytes) for files without recognized
    extensions or with generic extensions like .data.
    """
    images = []
    check_magic_exts = {"", ".data", ".bin", ".raw", ".000", ".001"}

    for root, _dirs, files in os.walk(scan_dir):
        for filename in files:
            filepath = Path(root) / filename
            ext = filepath.suffix.lower()

            if ext in extensions:
                images.append(filepath)
            elif ext in check_magic_exts:
                detected = _identify_by_magic(filepath)
                if detected and detected in extensions:
                    images.append(filepath)

    return images
