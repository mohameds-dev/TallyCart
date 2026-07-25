import os

from .easyocr_engine import EasyOCREngine
from .engine import OCREngine


def get_ocr_engine() -> OCREngine:
    engine_name = os.getenv('OCR_ENGINE', 'easyocr')
    if engine_name == 'easyocr':
        return EasyOCREngine()
    raise ValueError(f"Unknown OCR_ENGINE: {engine_name}")
