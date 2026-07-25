import pytest

from logic.ocr.easyocr_engine import EasyOCREngine
from logic.ocr.factory import get_ocr_engine


def test_get_ocr_engine_takes_no_env_var_and_returns_easyocr_engine_by_default(monkeypatch):
    monkeypatch.delenv('OCR_ENGINE', raising=False)
    engine = get_ocr_engine()
    assert isinstance(engine, EasyOCREngine)


def test_get_ocr_engine_takes_easyocr_env_var_and_returns_easyocr_engine(monkeypatch):
    monkeypatch.setenv('OCR_ENGINE', 'easyocr')
    engine = get_ocr_engine()
    assert isinstance(engine, EasyOCREngine)


def test_get_ocr_engine_takes_an_unknown_env_var_and_raises_value_error(monkeypatch):
    monkeypatch.setenv('OCR_ENGINE', 'nonexistent')
    with pytest.raises(ValueError):
        get_ocr_engine()
