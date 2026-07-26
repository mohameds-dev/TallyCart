from unittest.mock import MagicMock

import numpy as np

from logic.ocr.preprocessing import (
    detect_text_regions,
    enhance_text,
    mask_and_whiteout,
    preprocess_receipt_image,
)


def _fake_reader(horizontal_boxes=(), free_polygons=()):
    reader = MagicMock()
    reader.detect.return_value = ([list(horizontal_boxes)], [list(free_polygons)])
    return reader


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


def test_detect_text_regions_takes_a_reader_with_a_horizontal_box_and_returns_one_quad():
    reader = _fake_reader(horizontal_boxes=[[10, 50, 10, 30]])
    image = np.zeros((100, 100), dtype=np.uint8)
    regions = detect_text_regions(reader, image)
    assert len(regions) == 1


def test_detect_text_regions_takes_a_reader_with_a_free_polygon_and_returns_one_quad():
    reader = _fake_reader(free_polygons=[[[10, 10], [50, 10], [50, 30], [10, 30]]])
    image = np.zeros((100, 100), dtype=np.uint8)
    regions = detect_text_regions(reader, image)
    assert len(regions) == 1


def test_detect_text_regions_takes_a_reader_with_no_detections_and_returns_no_regions():
    reader = _fake_reader()
    image = np.zeros((100, 100), dtype=np.uint8)
    regions = detect_text_regions(reader, image)
    assert regions == []


def test_mask_and_whiteout_takes_an_image_and_a_quad_and_whites_out_everything_outside_it():
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    quad = np.array([[10, 10], [30, 10], [30, 30], [10, 30]])
    result, mask = mask_and_whiteout(image, [quad], margin_px=0)
    assert result[50, 50].tolist() == [255, 255, 255]


def test_mask_and_whiteout_takes_an_image_and_a_quad_and_keeps_the_content_inside_it():
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    quad = np.array([[10, 10], [30, 10], [30, 30], [10, 30]])
    result, mask = mask_and_whiteout(image, [quad], margin_px=0)
    assert result[20, 20].tolist() == [0, 0, 0]


def test_mask_and_whiteout_takes_a_margin_and_expands_the_kept_region_beyond_the_quad():
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    quad = np.array([[40, 40], [60, 40], [60, 60], [40, 60]])
    result, mask = mask_and_whiteout(image, [quad], margin_px=10)
    assert result[35, 50].tolist() == [0, 0, 0]


def test_preprocess_receipt_image_takes_a_reader_with_no_detections_and_reports_zero_text_regions():
    reader = _fake_reader()
    image = np.full((100, 100, 3), 255, dtype=np.uint8)
    result = preprocess_receipt_image(image, reader)
    assert result.text_region_count == 0


def test_preprocess_receipt_image_takes_a_reader_with_detections_and_reports_the_region_count():
    reader = _fake_reader(horizontal_boxes=[[10, 50, 10, 30], [10, 50, 40, 60]])
    image = np.full((100, 100, 3), 255, dtype=np.uint8)
    result = preprocess_receipt_image(image, reader)
    assert result.text_region_count == 2


def test_preprocess_receipt_image_takes_a_reader_with_detections_and_crops_to_the_detected_regions():
    reader = _fake_reader(horizontal_boxes=[[40, 60, 40, 60]])
    image = np.full((100, 100, 3), 255, dtype=np.uint8)
    result = preprocess_receipt_image(image, reader, margin_px=0)
    assert result.final_image.shape[0] <= 21
    assert result.final_image.shape[1] <= 21


def test_preprocess_receipt_image_takes_a_reader_with_no_detections_and_returns_the_enhanced_image_unchanged():
    reader = _fake_reader()
    image = np.full((100, 100, 3), 255, dtype=np.uint8)
    result = preprocess_receipt_image(image, reader)
    assert result.final_image.shape == (100, 100)
