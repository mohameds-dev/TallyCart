import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from logic.image_tools.preprocessing import enhance_receipt_file


def main(input_path: str, output_path: str) -> None:
    written = enhance_receipt_file(input_path, output_path)
    print(f"Saved enhanced image to {written}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python enhance_text.py input.jpg output.jpg")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
