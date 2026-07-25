from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from logic.ocr.easyocr_engine import EasyOCREngine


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


def test_resize_image_takes_an_image_wider_than_max_width_and_shrinks_it():
    engine = EasyOCREngine()
    image = np.zeros((100, 2000, 3), dtype=np.uint8)
    resized = engine._resize_image(image, max_width=1000)
    assert resized.shape[1] == 1000


def test_resize_image_takes_an_image_narrower_than_max_width_and_leaves_it_unchanged():
    engine = EasyOCREngine()
    image = np.zeros((100, 500, 3), dtype=np.uint8)
    resized = engine._resize_image(image, max_width=1000)
    assert resized.shape[1] == 500


def test_preprocess_image_takes_greyscale_config_and_returns_a_single_channel_image():
    engine = EasyOCREngine()
    image = np.zeros((50, 50, 3), dtype=np.uint8)
    processed = engine._preprocess_image(image, {'greyscale': True})
    assert processed.ndim == 2


def test_preprocess_image_takes_an_empty_config_and_returns_the_image_unchanged():
    engine = EasyOCREngine()
    image = np.zeros((50, 50, 3), dtype=np.uint8)
    processed = engine._preprocess_image(image, {})
    assert processed.shape == image.shape


def test_read_image_content_takes_a_path_and_returns_the_easyocr_reader_result():
    engine = EasyOCREngine(gpu=True)
    fake_reader = MagicMock()
    fake_reader.readtext.return_value = ['line one', 'line two']
    with patch('logic.ocr.easyocr_engine.easyocr.Reader', return_value=fake_reader) as mock_reader_cls:
        result = engine._read_image_content('processed.jpg')
    mock_reader_cls.assert_called_once_with(['en'], gpu=True)
    fake_reader.readtext.assert_called_once_with('processed.jpg', detail=0)
    assert result == ['line one', 'line two']


def test_extract_text_takes_an_image_path_and_returns_a_string():
    engine = EasyOCREngine()
    fake_image = np.zeros((50, 100, 3), dtype=np.uint8)
    with patch.object(EasyOCREngine, '_load_image', return_value=fake_image), \
         patch.object(EasyOCREngine, '_read_image_content', return_value=['line one', 'line two']), \
         patch.object(EasyOCREngine, '_save_image'):
        result = engine.extract_text('data/receipts_images/receipt1.jpg')
    assert isinstance(result, str)


def test_extract_text_takes_extracted_lines_and_joins_them_with_newlines():
    engine = EasyOCREngine()
    fake_image = np.zeros((50, 100, 3), dtype=np.uint8)
    with patch.object(EasyOCREngine, '_load_image', return_value=fake_image), \
         patch.object(EasyOCREngine, '_read_image_content', return_value=['line one', 'line two']), \
         patch.object(EasyOCREngine, '_save_image'):
        result = engine.extract_text('receipt1.jpg')
    assert result == 'line one\nline two'


def test_extract_text_takes_a_jpg_path_and_saves_the_processed_image_with_a_processed_suffix():
    engine = EasyOCREngine()
    fake_image = np.zeros((10, 10, 3), dtype=np.uint8)
    with patch.object(EasyOCREngine, '_load_image', return_value=fake_image), \
         patch.object(EasyOCREngine, '_read_image_content', return_value=['x']), \
         patch.object(EasyOCREngine, '_save_image') as mock_save:
        engine.extract_text('folder/receipt1.jpg')
    saved_path = mock_save.call_args[0][1]
    assert saved_path == 'folder/receipt1_processed.jpg'
