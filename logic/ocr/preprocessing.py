from dataclasses import dataclass

import cv2
import numpy as np


@dataclass
class PreprocessingResult:
    final_image: np.ndarray
    text_region_count: int


def enhance_text(image: np.ndarray, block_size: int = 25, c: int = 15) -> np.ndarray:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        blockSize=block_size,
        C=c,
    )


def detect_text_regions(reader, image: np.ndarray) -> list:
    horizontal_list, free_list = reader.detect(image)

    quads = []
    for box in horizontal_list[0]:
        x_min, x_max, y_min, y_max = box
        quads.append(np.array([
            [x_min, y_min], [x_max, y_min],
            [x_max, y_max], [x_min, y_max],
        ], dtype=np.int32))

    for poly in free_list[0]:
        quads.append(np.array(poly, dtype=np.int32))

    return quads


def mask_and_whiteout(image: np.ndarray, quads: list, margin_px: int = 15) -> tuple:
    mask = np.zeros(image.shape[:2], dtype=np.uint8)
    for quad in quads:
        cv2.fillPoly(mask, [quad], 255)

    if margin_px > 0:
        kernel = cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE, (margin_px * 2 + 1, margin_px * 2 + 1),
        )
        mask = cv2.dilate(mask, kernel)

    result = np.full_like(image, 255)
    result[mask == 255] = image[mask == 255]
    return result, mask


def preprocess_receipt_image(image: np.ndarray, reader, margin_px: int = 15) -> PreprocessingResult:
    enhanced = enhance_text(image)
    quads = detect_text_regions(reader, enhanced)
    if not quads:
        return PreprocessingResult(final_image=enhanced, text_region_count=0)

    masked, mask = mask_and_whiteout(enhanced, quads, margin_px=margin_px)
    x, y, w, h = cv2.boundingRect(mask)
    cropped = masked[y:y + h, x:x + w]
    return PreprocessingResult(final_image=cropped, text_region_count=len(quads))
