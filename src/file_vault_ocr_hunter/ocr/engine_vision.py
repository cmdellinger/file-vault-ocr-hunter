"""Apple Vision framework OCR engine.

All pyobjc imports are inside functions so this module is safe to import
in the main process while only initializing the Objective-C runtime in
multiprocessing worker processes (which use the 'spawn' start method).
"""

from __future__ import annotations


def is_available() -> bool:
    """Check if Apple Vision framework is available via pyobjc."""
    try:
        import Vision  # noqa: F401
        import Quartz  # noqa: F401
        return True
    except ImportError:
        return False


def ocr_image(image_path: str) -> list[tuple[str, float]]:
    """Perform OCR on a single image using Apple Vision framework.

    Returns list of (text, confidence) tuples for each recognized text block.
    Uses Quartz CIImage for loading, which natively supports HEIC and all
    macOS image formats. Returns empty list for unreadable/corrupted files.
    """
    import objc
    import Vision
    import Quartz
    from Foundation import NSURL

    results = []

    with objc.autorelease_pool():
        input_url = NSURL.fileURLWithPath_(image_path)
        input_image = Quartz.CIImage.imageWithContentsOfURL_(input_url)

        if input_image is None:
            return []

        handler = (
            Vision.VNImageRequestHandler
            .alloc()
            .initWithCIImage_options_(input_image, {})
        )

        request = Vision.VNRecognizeTextRequest.alloc().init()
        # 0 = VNRequestTextRecognitionLevelAccurate
        request.setRecognitionLevel_(0)
        request.setUsesLanguageCorrection_(True)

        success, error = handler.performRequests_error_([request], None)

        if success and request.results():
            for observation in request.results():
                candidates = observation.topCandidates_(1)
                if candidates:
                    candidate = candidates[0]
                    results.append((
                        candidate.string(),
                        candidate.confidence(),
                    ))

    return results
