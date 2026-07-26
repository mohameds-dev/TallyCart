from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from logic.ocr.easyocr_engine import EasyOCREngine
from logic.ocr.errors import NoTextDetectedError
from logic.ocr.preprocessing import PreprocessingResult


def test_load_image_takes_a_valid_path_and_returns_the_decoded_image():
    engine = EasyOCREngine()
    fake_image = np.zeros((10, 10, 3), dtype=np.uint8)
    with patch('logic.ocr.easyocr_engine.cv2.imread', return_value=fake_image):
        result = engine._load_image('data/receipts_images/receipt1.jpg')
    assert result is fake_image


def test_load_image_takes_an_unreadable_path_and_raises_value_error():
    engine = EasyOCREngine()
    with patch('logic.ocr.easyocr_engine.cv2.imread', return_value=None):
        with pytest.raises(ValueError):
            engine._load_image('missing.jpg')


def test_get_reader_creates_an_easyocr_reader_with_the_configured_gpu_flag():
    engine = EasyOCREngine(gpu=True)
    fake_reader = MagicMock()
    with patch('logic.ocr.easyocr_engine.easyocr.Reader', return_value=fake_reader) as mock_reader_cls:
        reader = engine._get_reader()
    mock_reader_cls.assert_called_once_with(['en'], gpu=True)
    assert reader is fake_reader


def test_get_reader_reuses_the_same_reader_across_calls():
    engine = EasyOCREngine()
    fake_reader = MagicMock()
    with patch('logic.ocr.easyocr_engine.easyocr.Reader', return_value=fake_reader) as mock_reader_cls:
        engine._get_reader()
        engine._get_reader()
    mock_reader_cls.assert_called_once()


def test_extract_text_takes_an_image_with_detected_text_and_returns_the_joined_lines():
    engine = EasyOCREngine()
    fake_image = np.zeros((10, 10, 3), dtype=np.uint8)
    fake_reader = MagicMock()
    fake_reader.readtext.return_value = ['line one', 'line two']
    fake_processed = PreprocessingResult(final_image=np.zeros((10, 10), dtype=np.uint8), text_region_count=2)
    with patch.object(EasyOCREngine, '_load_image', return_value=fake_image), \
         patch.object(EasyOCREngine, '_get_reader', return_value=fake_reader), \
         patch('logic.ocr.easyocr_engine.preprocess_receipt_image', return_value=fake_processed):
        result = engine.extract_text('receipt1.jpg')
    assert result == 'line one\nline two'


def test_extract_text_takes_an_image_with_no_detected_text_and_raises_no_text_detected_error():
    engine = EasyOCREngine()
    fake_image = np.zeros((10, 10, 3), dtype=np.uint8)
    fake_reader = MagicMock()
    fake_processed = PreprocessingResult(final_image=np.zeros((10, 10), dtype=np.uint8), text_region_count=0)
    with patch.object(EasyOCREngine, '_load_image', return_value=fake_image), \
         patch.object(EasyOCREngine, '_get_reader', return_value=fake_reader), \
         patch('logic.ocr.easyocr_engine.preprocess_receipt_image', return_value=fake_processed):
        with pytest.raises(NoTextDetectedError):
            engine.extract_text('receipt1.jpg')
    fake_reader.readtext.assert_not_called()


def test_extract_text_takes_an_image_and_calls_preprocess_receipt_image_with_the_loaded_image_and_reader():
    engine = EasyOCREngine()
    fake_image = np.zeros((10, 10, 3), dtype=np.uint8)
    fake_reader = MagicMock()
    fake_reader.readtext.return_value = ['x']
    fake_processed = PreprocessingResult(final_image=np.zeros((10, 10), dtype=np.uint8), text_region_count=1)
    with patch.object(EasyOCREngine, '_load_image', return_value=fake_image), \
         patch.object(EasyOCREngine, '_get_reader', return_value=fake_reader), \
         patch('logic.ocr.easyocr_engine.preprocess_receipt_image', return_value=fake_processed) as mock_preprocess:
        engine.extract_text('receipt1.jpg')
    mock_preprocess.assert_called_once_with(fake_image, fake_reader)


def test_extract_text_takes_a_preprocessed_image_and_calls_readtext_with_it():
    engine = EasyOCREngine()
    fake_image = np.zeros((10, 10, 3), dtype=np.uint8)
    fake_reader = MagicMock()
    fake_reader.readtext.return_value = ['x']
    fake_final_image = np.zeros((10, 10), dtype=np.uint8)
    fake_processed = PreprocessingResult(final_image=fake_final_image, text_region_count=1)
    with patch.object(EasyOCREngine, '_load_image', return_value=fake_image), \
         patch.object(EasyOCREngine, '_get_reader', return_value=fake_reader), \
         patch('logic.ocr.easyocr_engine.preprocess_receipt_image', return_value=fake_processed):
        engine.extract_text('receipt1.jpg')
    called_image = fake_reader.readtext.call_args[0][0]
    assert called_image is fake_final_image
