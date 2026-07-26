import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import cv2

from logic.ocr.preprocessing import enhance_text


def main(input_path, output_path):
    image = cv2.imread(input_path)
    if image is None:
        raise FileNotFoundError(f"Could not read image: {input_path}")

    result = enhance_text(image)
    cv2.imwrite(output_path, result)
    print(f"Saved enhanced image to {output_path}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python enhance_text.py input.jpg output.jpg")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
