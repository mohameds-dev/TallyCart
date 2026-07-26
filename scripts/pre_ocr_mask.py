import cv2
import numpy as np
import sys
import easyocr


def get_reader(langs=("en",), gpu=True):
    return easyocr.Reader(list(langs), gpu=gpu)


def detect_text_regions(reader, image):
    horizontal_list, free_list = reader.detect(image)

    quads = []
    for box in horizontal_list[0]:
        x_min, x_max, y_min, y_max = box
        quads.append(np.array([
            [x_min, y_min], [x_max, y_min],
            [x_max, y_max], [x_min, y_max]
        ], dtype=np.int32))

    for poly in free_list[0]:
        quads.append(np.array(poly, dtype=np.int32))

    return quads


def mask_and_whiteout(image, quads, margin_px=15):
    mask = np.zeros(image.shape[:2], dtype=np.uint8)
    for q in quads:
        cv2.fillPoly(mask, [q], 255)

    if margin_px > 0:
        kernel = cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE, (margin_px * 2 + 1, margin_px * 2 + 1)
        )
        mask = cv2.dilate(mask, kernel)

    result = np.full_like(image, 255)
    result[mask == 255] = image[mask == 255]
    return result, mask


def preprocess_receipt(input_path, output_path, margin_px=15, crop=True, reader=None):
    image = cv2.imread(input_path)
    if image is None:
        raise FileNotFoundError(f"Could not read image: {input_path}")

    if reader is None:
        reader = get_reader()

    quads = detect_text_regions(reader, image)
    if not quads:
        print("No text regions detected, saving original image unchanged.")
        cv2.imwrite(output_path, image)
        return

    cleaned, mask = mask_and_whiteout(image, quads, margin_px=margin_px)

    if crop:
        x, y, w, h = cv2.boundingRect(mask)
        cleaned = cleaned[y:y + h, x:x + w]

    cv2.imwrite(output_path, cleaned)
    print(f"Detected {len(quads)} text regions. Saved cleaned image to {output_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python pre_ocr_mask.py input.jpg output.jpg")
        sys.exit(1)
    preprocess_receipt(sys.argv[1], sys.argv[2])
