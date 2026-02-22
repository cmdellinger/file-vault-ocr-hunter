"""Top-level orchestrator for the FileVault recovery key scanner."""

from __future__ import annotations

import time

from tqdm import tqdm

from .config import ScanConfig
from .discovery.images import discover_images
from .discovery.files import discover_interesting_files
from .filescan.plist_scanner import scan_plist
from .filescan.keychain_scanner import scan_keychain
from .filescan.text_scanner import scan_text_file
from .filescan.filename_scanner import scan_filenames
from .ocr.batch import BatchOCRProcessor
from .results.progress import ProgressTracker
from .results.reporter import ScanResults, Reporter


class VaultKeyScanner:
    def __init__(self, config: ScanConfig):
        self.config = config
        self.reporter = Reporter()

    def run(self) -> ScanResults:
        results = ScanResults()
        start_time = time.time()

        print(f"Scanning: {self.config.scan_dir}")
        print(f"Mode: {self.config.mode}")
        if self.config.mode in ("ocr", "both"):
            print(f"OCR engine: {self.config.ocr_engine}")
            print(f"Workers: {self.config.num_workers}")
            print(f"Relaxed matching: {self.config.relaxed_matching}")
        print()

        # --- OCR scan ---
        if self.config.mode in ("ocr", "both"):
            self._run_ocr_scan(results)

        # --- File scan ---
        if self.config.mode in ("files", "both"):
            self._run_file_scan(results)

        results.scan_duration_seconds = time.time() - start_time

        # Output
        self.reporter.print_summary(results)
        self.reporter.write_json(results, self.config.output_path)

        return results

    def _run_ocr_scan(self, results: ScanResults):
        print("Discovering image files...")
        images = discover_images(
            self.config.scan_dir,
            self.config.image_extensions,
            self.config.verbosity,
        )
        results.total_images_discovered = len(images)
        print(f"Found {len(images)} image files.")

        if not images:
            return

        if self.config.dry_run:
            print("Dry run mode - skipping OCR processing.")
            if self.config.verbosity >= 1:
                for img in images[:50]:
                    print(f"  {img}")
                if len(images) > 50:
                    print(f"  ... and {len(images) - 50} more")
            return

        # Check OCR engine availability
        engine = self._resolve_engine()
        if engine is None:
            print(
                "Error: No OCR engine available.\n"
                "Install pyobjc for Vision: pip install pyobjc-framework-Vision pyobjc-framework-Quartz\n"
                "Or install Tesseract: brew install tesseract && pip install pytesseract"
            )
            return

        print(f"Using OCR engine: {engine}")

        progress_tracker = ProgressTracker(self.config.progress_db_path)

        try:
            processor = BatchOCRProcessor(self.config)
            # Override engine to resolved value
            self.config.ocr_engine = engine
            ocr_results = processor.process_images(images, progress_tracker)

            results.total_images_scanned = len(ocr_results)
            results.total_images_with_text = sum(
                1 for r in ocr_results if r.get("ocr_text")
            )
            results.total_errors = sum(
                1 for r in ocr_results if r.get("error")
            )

            for r in ocr_results:
                if r["matches"]:
                    results.ocr_matches.append(r)
                elif r["keywords"]:
                    results.keyword_hits.append(r)
        finally:
            progress_tracker.close()

    def _run_file_scan(self, results: ScanResults):
        print("\nScanning non-image files...")
        categories = discover_interesting_files(self.config.scan_dir)

        total = sum(len(v) for v in categories.values())
        print(f"Found {total} interesting non-image files:")
        for cat, paths in categories.items():
            if paths:
                print(f"  {cat}: {len(paths)}")
        print()

        # Scan plists
        if categories["plist"]:
            for filepath in tqdm(categories["plist"], desc="Scanning plists", unit="file"):
                result = scan_plist(filepath)
                if result:
                    results.file_scan_results.append(result)

        # Scan keychains
        for filepath in categories["keychain"]:
            result = scan_keychain(filepath)
            if result:
                results.file_scan_results.append(result)

        # Scan text files
        if categories["text"]:
            for filepath in tqdm(categories["text"], desc="Scanning text files", unit="file"):
                result = scan_text_file(filepath)
                if result:
                    results.file_scan_results.append(result)

        # Scan filenames
        all_paths = []
        for paths in categories.values():
            all_paths.extend(paths)
        filename_matches = scan_filenames(all_paths)
        results.file_scan_results.extend(filename_matches)

    def _resolve_engine(self) -> str | None:
        """Determine which OCR engine to use."""
        if self.config.ocr_engine == "vision":
            from .ocr.engine_vision import is_available
            return "vision" if is_available() else None
        elif self.config.ocr_engine == "tesseract":
            from .ocr.engine_tesseract import is_available
            return "tesseract" if is_available() else None
        else:  # auto
            try:
                from .ocr.engine_vision import is_available as vision_avail
                if vision_avail():
                    return "vision"
            except ImportError:
                pass
            try:
                from .ocr.engine_tesseract import is_available as tess_avail
                if tess_avail():
                    return "tesseract"
            except ImportError:
                pass
            return None
