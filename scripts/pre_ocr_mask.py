import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import cv2
import easyocr

from logic.ocr.preprocessing import preprocess_receipt_image


def main(input_path, output_path, gpu=True):
    image = cv2.imread(input_path)
    if image is None:
        raise FileNotFoundError(f"Could not read image: {input_path}")

    reader = easyocr.Reader(['en'], gpu=gpu)
    result = preprocess_receipt_image(image, reader)
    if result.text_region_count == 0:
        print("No text regions detected, saving original image unchanged.")
        cv2.imwrite(output_path, image)
        return

    cv2.imwrite(output_path, result.final_image)
    print(f"Detected {result.text_region_count} text regions. Saved cleaned image to {output_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python pre_ocr_mask.py input.jpg output.jpg")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
