from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from django.utils import timezone

from logic.receipt_parsing.schema import ReceiptDataSchema
from products.models import PriceSnapshot, Product, Tag
from shops.models import Shop


@dataclass(frozen=True)
class IngestionSummary:
    """Counts produced when persisting structured receipt items to the catalog."""

    shop_id: int | None
    products_created: int
    snapshots_created: int
    snapshots_skipped: int


def _parse_receipt_date(receipt_datetime: str | None) -> date:
    if not receipt_datetime:
        return timezone.now().date()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(receipt_datetime.strip(), fmt).date()
        except ValueError:
            continue
    return timezone.now().date()


def _resolve_unit_price(unit_price: float | None, price: float | None, quantity: float) -> Decimal | None:
    if unit_price is not None:
        raw = Decimal(str(unit_price))
    elif price is not None and quantity > 0:
        raw = Decimal(str(price)) / Decimal(str(quantity))
    else:
        return None
    return raw.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def ingest_receipt_data(
    receipt_data: ReceiptDataSchema | dict,
    source: str = "receipt scan",
) -> IngestionSummary:
    """Persist validated receipt data into Shop, Product, Tag, and PriceSnapshot rows."""
    schema = (
        receipt_data
        if isinstance(receipt_data, ReceiptDataSchema)
        else ReceiptDataSchema.model_validate(receipt_data)
    )
    receipt_date = _parse_receipt_date(schema.receipt_datetime)

    products_created = 0
    snapshots_created = 0
    snapshots_skipped = 0

    with transaction.atomic():
        shop = None
        if schema.store_name and schema.store_name.strip():
            shop, _ = Shop.objects.get_or_create(
                name=schema.store_name.strip(),
                defaults={"address": (schema.store_address or "").strip()},
            )

        for item in schema.items:
            unit_price = _resolve_unit_price(item.unit_price, item.price, item.quantity)
            if unit_price is None:
                continue

            product, created_product = Product.objects.get_or_create(name=item.item.strip())
            if created_product:
                products_created += 1

            for tag_name in item.tags:
                cleaned_tag = tag_name.strip()
                if cleaned_tag:
                    tag, _ = Tag.objects.get_or_create(name=cleaned_tag)
                    product.tags.add(tag)

            _, created_snapshot = PriceSnapshot.objects.get_or_create(
                product=product,
                shop=shop,
                date=receipt_date,
                unit=item.unit.strip() or "unit",
                unit_price=unit_price,
                currency=schema.currency.upper(),
                defaults={"source": source},
            )
            if created_snapshot:
                snapshots_created += 1
            else:
                snapshots_skipped += 1

    return IngestionSummary(
        shop_id=shop.pk if shop is not None else None,
        products_created=products_created,
        snapshots_created=snapshots_created,
        snapshots_skipped=snapshots_skipped,
    )
