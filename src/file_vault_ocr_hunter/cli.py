from __future__ import annotations

import argparse
import os


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fv-hunter",
        description="Scan recovered files for FileVault 2 recovery keys using OCR",
    )

    parser.add_argument(
        "scan_dir",
        help="Path to the directory containing recovered files",
    )
    parser.add_argument(
        "--output", "-o",
        default="results/scan_results.json",
        help="Output JSON file path (default: results/scan_results.json)",
    )
    parser.add_argument(
        "--mode",
        choices=["ocr", "files", "both"],
        default="both",
        help="Scan mode: ocr (images only), files (non-image files only), both (default: both)",
    )
    parser.add_argument(
        "--workers", "-w",
        type=int,
        default=max(1, os.cpu_count() // 2),
        help=f"Number of parallel workers (default: {max(1, os.cpu_count() // 2)})",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Resume from a previous interrupted scan",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="count",
        default=0,
        help="Increase verbosity (repeatable: -v, -vv, -vvv)",
    )
    parser.add_argument(
        "--ocr-engine",
        choices=["vision", "tesseract", "auto"],
        default="auto",
        help="OCR engine to use (default: auto - tries Vision first, then Tesseract)",
    )
    parser.add_argument(
        "--relaxed",
        action="store_true",
        help="Use relaxed pattern matching (tolerates OCR errors in key format)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Discover files only, do not perform OCR",
    )
    parser.add_argument(
        "--extensions",
        default=None,
        help="Comma-separated list of image extensions to scan (e.g., jpg,png,tiff)",
    )

    return parser
