"""Tesseract OCR fallback engine."""

from __future__ import annotations


def is_available() -> bool:
    """Check if Tesseract is available."""
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
        return True
    except (ImportError, Exception):
        return False


def ocr_image(image_path: str) -> list[tuple[str, float]]:
    """Perform OCR on a single image using Tesseract.

    Returns list of (text, confidence) tuples.
    """
    from PIL import Image
    import pytesseract

    try:
        img = Image.open(image_path)
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        results = []
        for i, text in enumerate(data["text"]):
            text = text.strip()
            if text:
                conf = float(data["conf"][i]) / 100.0
                if conf > 0:
                    results.append((text, conf))
        return results
    except Exception:
        return []
