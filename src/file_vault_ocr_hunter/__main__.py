from __future__ import annotations

import sys

from .cli import build_parser
from .config import ScanConfig
from .scanner import VaultKeyScanner


def main():
    parser = build_parser()
    args = parser.parse_args()

    config = ScanConfig.from_args(args)

    if not config.scan_dir.exists():
        print(f"Error: scan directory does not exist: {config.scan_dir}", file=sys.stderr)
        sys.exit(1)
    if not config.scan_dir.is_dir():
        print(f"Error: not a directory: {config.scan_dir}", file=sys.stderr)
        sys.exit(1)

    scanner = VaultKeyScanner(config)
    results = scanner.run()

    sys.exit(0 if results.ocr_matches else 1)


if __name__ == "__main__":
    main()
