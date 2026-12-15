from PIL import Image

from logic.receipt_parsing.context import (
    ReceiptContext,
    ShopHint,
    build_receipt_prompt,
    inspect_image_metadata,
)


def test_inspect_image_metadata_reads_dimensions_and_format(tmp_path):
    img_path = tmp_path / "sample.jpg"
    Image.new("RGB", (120, 240), color="white").save(img_path, format="JPEG")

    meta = inspect_image_metadata(img_path)

    assert meta.path == img_path.resolve()
    assert meta.width == 120
    assert meta.height == 240
    assert meta.image_format == "JPEG"
    assert meta.file_size_bytes > 0


def test_build_receipt_prompt_includes_image_path_shops_units_and_enhance_tip(tmp_path):
    img_path = tmp_path / "receipt.jpg"
    Image.new("RGB", (100, 100), color="white").save(img_path, format="JPEG")
    enhanced_path = tmp_path / "receipt_enhanced.png"

    ctx = ReceiptContext(
        image=inspect_image_metadata(img_path),
        enhanced_image_path=enhanced_path,
        known_shops=[ShopHint(name="Aldi", address="100 Main St")],
    )

    prompt = build_receipt_prompt(ctx)

    assert str(img_path.resolve()) in prompt
    assert str(enhanced_path) in prompt
    assert "Aldi" in prompt
    assert "100 Main St" in prompt
    assert "scripts/enhance_text.py" in prompt
    assert "lb" in prompt
