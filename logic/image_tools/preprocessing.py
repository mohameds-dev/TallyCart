from pathlib import Path

import cv2
import numpy as np


def enhance_text(image: np.ndarray, block_size: int = 25, c: int = 15) -> np.ndarray:
    """Convert a receipt image to high-contrast grayscale via adaptive thresholding."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        blockSize=block_size,
        C=c,
    )


def enhance_receipt_file(
    input_path: str | Path,
    output_path: str | Path | None = None,
    block_size: int = 25,
    c: int = 15,
) -> Path:
    """Load an image file, enhance receipt text contrast, and write to disk."""
    src = Path(input_path)
    image = cv2.imread(str(src))
    if image is None:
        raise FileNotFoundError(f"Could not read image: {src}")

    dst = Path(output_path) if output_path is not None else src.with_name(f"{src.stem}_enhanced.png")
    dst.parent.mkdir(parents=True, exist_ok=True)
    enhanced = enhance_text(image, block_size=block_size, c=c)
    cv2.imwrite(str(dst), enhanced)
    return dst
