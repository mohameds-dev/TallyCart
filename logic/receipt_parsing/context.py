from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

from logic.receipt_parsing.schema import KNOWN_UNITS


@dataclass(frozen=True)
class ImageMetadata:
    """Basic file and pixel metadata for a receipt image."""

    path: Path
    width: int
    height: int
    image_format: str | None
    file_size_bytes: int


@dataclass(frozen=True)
class ShopHint:
    """Known store name/address hint from the catalog to normalize store names."""

    name: str
    address: str = ""


@dataclass(frozen=True)
class ReceiptContext:
    """Prompt context bundled for the CLI agent analyzing a receipt."""

    image: ImageMetadata
    enhanced_image_path: Path | None = None
    known_shops: list[ShopHint] = field(default_factory=list)
    allowed_units: tuple[str, ...] = KNOWN_UNITS


def inspect_image_metadata(image_path: str | Path) -> ImageMetadata:
    """Read dimensions, format, and byte size for a receipt image."""
    resolved = Path(image_path).resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"Receipt image not found: {resolved}")

    with Image.open(resolved) as img:
        width, height = img.size
        image_format = img.format

    return ImageMetadata(
        path=resolved,
        width=width,
        height=height,
        image_format=image_format,
        file_size_bytes=resolved.stat().st_size,
    )


def build_receipt_prompt(context: ReceiptContext) -> str:
    """Render a self-contained prompt instructing the CLI agent how to extract receipt JSON."""
    lines = [
        "Analyze the grocery receipt image and return ONLY valid JSON matching the provided schema.",
        "",
        "Receipt image:",
        f"- Original path: {context.image.path}",
        f"- Dimensions: {context.image.width}x{context.image.height} ({context.image.image_format or 'unknown'})",
        f"- File size: {context.image.file_size_bytes} bytes",
    ]
    if context.enhanced_image_path is not None:
        lines.append(f"- Pre-enhanced high-contrast path: {context.enhanced_image_path}")

    lines.extend([
        "",
        "Image enhancement tool (optional if text is faint or low-contrast):",
        f"  uv run python scripts/enhance_text.py \"{context.image.path}\" /tmp/receipt_enhanced.png",
        "",
        "Field guidelines:",
        "- store_name: store name if visible, else null",
        "- store_address: store street address if visible, else null",
        "- receipt_datetime: YYYY-MM-DD HH:MM if visible, else null",
        "- currency: 3-letter ISO code (default USD)",
        f"- items[].unit: prefer one of {', '.join(context.allowed_units)}",
        "- items[].item: descriptive product name including qualifiers (e.g. 'Beef Ground (90/10)')",
        "- items[].unit_price: price per single unit, or null if only line total is shown",
        "- items[].price: total line price",
        "- errors: empty string if clean, otherwise brief note on illegible/ambiguous regions",
    ])

    if context.known_shops:
        lines.append("")
        lines.append("Known shops in catalog (reuse exact name/address when matching):")
        for shop in context.known_shops:
            addr = f" ({shop.address})" if shop.address else ""
            lines.append(f"- {shop.name}{addr}")

    return "\n".join(lines)
