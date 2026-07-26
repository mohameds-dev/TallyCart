import cv2
import sys


def enhance_text(image, block_size=25, c=15):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return cv2.adaptiveThreshold(
        gray, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        blockSize=block_size,
        C=c
    )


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