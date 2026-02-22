from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

IMAGE_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif",
    ".gif", ".heic", ".heif", ".webp", ".icns", ".ico",
    ".psd", ".pcx", ".tga", ".sgi", ".rgb",
}

TEXT_EXTENSIONS = {
    ".txt", ".rtf", ".md", ".csv", ".log", ".text",
    ".strings", ".cfg", ".conf", ".ini", ".xml",
}

DOCUMENT_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".pages", ".odt",
}


@dataclass
class ScanConfig:
    scan_dir: Path
    output_path: Path = Path("results/scan_results.json")
    mode: Literal["ocr", "files", "both"] = "both"
    num_workers: int = field(default_factory=lambda: max(1, os.cpu_count() // 2))
    resume: bool = False
    verbosity: int = 0
    ocr_engine: Literal["vision", "tesseract", "auto"] = "auto"
    relaxed_matching: bool = False
    dry_run: bool = False
    image_extensions: set[str] = field(default_factory=lambda: IMAGE_EXTENSIONS.copy())

    @property
    def progress_db_path(self) -> Path:
        return self.output_path.parent / ".fv_hunter_progress.db"

    @classmethod
    def from_args(cls, args) -> ScanConfig:
        scan_dir = Path(args.scan_dir).resolve()
        output_path = Path(args.output).resolve()

        extensions = IMAGE_EXTENSIONS.copy()
        if args.extensions:
            extensions = {
                ext if ext.startswith(".") else f".{ext}"
                for ext in args.extensions.split(",")
            }

        return cls(
            scan_dir=scan_dir,
            output_path=output_path,
            mode=args.mode,
            num_workers=args.workers,
            resume=args.resume,
            verbosity=args.verbose,
            ocr_engine=args.ocr_engine,
            relaxed_matching=args.relaxed,
            dry_run=args.dry_run,
            image_extensions=extensions,
        )
