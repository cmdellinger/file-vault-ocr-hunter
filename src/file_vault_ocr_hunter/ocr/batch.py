"""Batch OCR orchestration with multiprocessing."""

from __future__ import annotations

import multiprocessing
from pathlib import Path

from tqdm import tqdm

from ..config import ScanConfig
from ..results.progress import ProgressTracker
from .worker import process_single_image


class BatchOCRProcessor:
    def __init__(self, config: ScanConfig):
        self.config = config

    def process_images(
        self,
        image_paths: list[Path],
        progress_tracker: ProgressTracker,
    ) -> list[dict]:
        """Process images in parallel using multiprocessing.Pool.

        Uses 'spawn' start method (macOS default, pyobjc-safe).
        maxtasksperchild=50 to prevent Vision framework memory leaks.
        imap_unordered with chunksize=1 for smooth progress tracking.
        """
        # Filter already-processed images if resuming
        if self.config.resume:
            completed = progress_tracker.get_completed_paths()
            remaining = [p for p in image_paths if str(p) not in completed]
            skipped = len(image_paths) - len(remaining)
            if skipped:
                tqdm.write(f"Resuming: skipping {skipped} already-processed images")
            image_paths = remaining

        if not image_paths:
            tqdm.write("No images to process.")
            return []

        args = [
            (str(p), self.config.ocr_engine, self.config.relaxed_matching)
            for p in image_paths
        ]

        all_results = []
        ctx = multiprocessing.get_context("spawn")

        with ctx.Pool(
            processes=self.config.num_workers,
            maxtasksperchild=50,
        ) as pool:
            with tqdm(total=len(args), desc="OCR scanning", unit="img") as pbar:
                for result in pool.imap_unordered(
                    process_single_image, args, chunksize=1
                ):
                    all_results.append(result)
                    progress_tracker.mark_done(result["path"])
                    pbar.update(1)

                    # Real-time output for matches
                    if result["matches"]:
                        tqdm.write(
                            f"\n{'='*60}\n"
                            f"*** RECOVERY KEY FOUND ***\n"
                            f"  File: {result['path']}\n"
                            f"  Keys: {[m['matched_text'] for m in result['matches']]}\n"
                            f"  Confidence: {result['confidence']:.2f}\n"
                            f"{'='*60}\n"
                        )
                    elif result["keywords"]:
                        tqdm.write(
                            f"  [keyword hit] {result['path']}: "
                            f"{result['keywords']}"
                        )
                    elif result["error"] and self.config.verbosity >= 2:
                        tqdm.write(f"  [error] {result['path']}: {result['error']}")

        return all_results
