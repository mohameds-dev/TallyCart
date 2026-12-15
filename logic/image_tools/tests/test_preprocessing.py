import numpy as np
import pytest
import cv2

from logic.image_tools.preprocessing import enhance_receipt_file, enhance_text


def test_enhance_text_takes_a_color_image_and_returns_a_single_channel_image():
    image = np.full((50, 50, 3), 255, dtype=np.uint8)
    result = enhance_text(image)
    assert result.ndim == 2


def test_enhance_text_takes_an_image_with_a_dark_mark_on_white_and_returns_black_at_that_mark():
    image = np.full((50, 50, 3), 255, dtype=np.uint8)
    image[20:30, 20:30] = 0
    result = enhance_text(image)
    assert result[25, 25] < 128


def test_enhance_text_takes_a_blank_white_image_and_returns_an_all_white_result():
    image = np.full((50, 50, 3), 255, dtype=np.uint8)
    result = enhance_text(image)
    assert result.min() == 255


def test_enhance_receipt_file_writes_enhanced_image_to_output_path(tmp_path):
    input_path = tmp_path / "receipt.png"
    output_path = tmp_path / "enhanced.png"
    sample = np.full((40, 40, 3), 255, dtype=np.uint8)
    sample[10:20, 10:20] = 0
    cv2.imwrite(str(input_path), sample)

    written = enhance_receipt_file(input_path, output_path)

    assert written == output_path
    assert output_path.exists()
    loaded = cv2.imread(str(output_path), cv2.IMREAD_GRAYSCALE)
    assert loaded is not None
    assert loaded[15, 15] < 128


def test_enhance_receipt_file_raises_when_input_is_missing(tmp_path):
    with pytest.raises(FileNotFoundError):
        enhance_receipt_file(tmp_path / "missing.jpg")
