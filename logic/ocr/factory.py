import os

from .easyocr_engine import EasyOCREngine
from .engine import OCREngine

_ENGINES = {
    'easyocr': EasyOCREngine,
}


def get_ocr_engine() -> OCREngine:
    engine_name = os.getenv('OCR_ENGINE', 'easyocr')
    try:
        return _ENGINES[engine_name]()
    except KeyError:
        raise ValueError(f"Unknown OCR_ENGINE: {engine_name}")
