from dataclasses import dataclass

from .normalization import convert_price_to_float, format_date, validate_unit


class InvalidPriceRow(Exception):
    pass


@dataclass
class NormalizedPriceRow:
    product_name: str
    tags: list
    store_name: str
    store_location: str
    date: object
    unit: str
    unit_price: object
    store_product_id: str
    currency: str
    source: str


def normalize_price_row(raw_row: dict) -> NormalizedPriceRow:
    unit = raw_row['unit']
    try:
        validate_unit(unit)
    except ValueError as e:
        raise InvalidPriceRow(str(e)) from e

    return NormalizedPriceRow(
        product_name=raw_row['product_name'],
        tags=raw_row['tags'].split(' '),
        store_name=raw_row['store_name'],
        store_location=raw_row['store_location'],
        date=format_date(raw_row['date']),
        unit=unit,
        unit_price=convert_price_to_float(raw_row['unit_price']),
        store_product_id=raw_row['store_product_id'],
        currency=raw_row.get('currency', 'USD'),
        source=raw_row.get('source', 'manual input'),
    )
