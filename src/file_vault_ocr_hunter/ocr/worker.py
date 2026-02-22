"""Multiprocessing worker function for OCR processing.

This module contains the top-level worker function that runs in each
spawned process. It must be importable and picklable.
"""

from __future__ import annotations


def process_single_image(args: tuple) -> dict:
    """Process a single image: run OCR, then pattern match.

    Args:
        args: Tuple of (image_path_str, ocr_engine_name, relaxed_matching)

    Returns:
        Dict with keys: path, ocr_text, matches, keywords, confidence, error
    """
    image_path, engine_name, relaxed = args

    try:
        # Import OCR engine inside worker (critical for pyobjc safety)
        if engine_name == "vision":
            from .engine_vision import ocr_image
            text_results = ocr_image(image_path)
        elif engine_name == "tesseract":
            from .engine_tesseract import ocr_image
            text_results = ocr_image(image_path)
        else:  # auto: try vision first
            try:
                from .engine_vision import ocr_image
                text_results = ocr_image(image_path)
            except ImportError:
                from .engine_tesseract import ocr_image as ocr_tess
                text_results = ocr_tess(image_path)

        if not text_results:
            return {
                "path": image_path,
                "ocr_text": "",
                "matches": [],
                "keywords": [],
                "confidence": 0.0,
                "error": None,
            }

        # Combine all text blocks
        full_text = " ".join(t for t, _c in text_results)
        max_confidence = max((c for _t, c in text_results), default=0.0)

        # Pattern matching
        from ..patterns.matcher import find_recovery_keys
        from ..patterns.keywords import find_keywords

        key_matches = find_recovery_keys(full_text, relaxed=relaxed)
        keyword_matches = find_keywords(full_text)

        return {
            "path": image_path,
            "ocr_text": full_text if (key_matches or keyword_matches) else "",
            "matches": key_matches,
            "keywords": keyword_matches,
            "confidence": max_confidence,
            "error": None,
        }
    except Exception as e:
        return {
            "path": image_path,
            "ocr_text": "",
            "matches": [],
            "keywords": [],
            "confidence": 0.0,
            "error": str(e),
        }
