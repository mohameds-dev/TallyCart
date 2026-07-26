import cv2
import easyocr

from .errors import NoTextDetectedError
from .preprocessing import preprocess_receipt_image


class EasyOCREngine:
    def __init__(self, gpu: bool = True):
        self._gpu = gpu
        self._reader = None

    def extract_text(self, image_path: str) -> str:
        image = self._load_image(image_path)
        reader = self._get_reader()
        result = preprocess_receipt_image(image, reader)
        if result.text_region_count == 0:
            raise NoTextDetectedError("No text detected in image")
        extracted_lines = reader.readtext(result.final_image, detail=0)
        return "\n".join(extracted_lines)

    def _load_image(self, image_path):
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image from {image_path}")
        return image

    def _get_reader(self):
        if self._reader is None:
            self._reader = easyocr.Reader(['en'], gpu=self._gpu)
        return self._reader
