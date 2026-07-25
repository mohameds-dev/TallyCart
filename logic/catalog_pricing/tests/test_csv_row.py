from datetime import datetime
from decimal import Decimal

import pytest

from logic.catalog_pricing.csv_row import InvalidPriceRow, NormalizedPriceRow, normalize_price_row

VALID_ROW = {
    'store_product_id': '30669',
    'date': '2/20/2025',
    'product_name': 'bananas',
    'tags': 'banana fruit multiple_words_tag',
    'unit': 'lb',
    'units_per_pack': '3',
    'packs_bought': '1',
    'sale_price': '$1.49',
    'unit_price': '$0.4967',
    'store_name': 'Costco Wholesale Pearland  #1221',
    'store_location': '3500 Business Center Drive, Pearland TX 77584',
}


def test_normalize_price_row_takes_a_valid_row_and_returns_a_normalized_price_row():
    result = normalize_price_row(VALID_ROW)
    assert isinstance(result, NormalizedPriceRow)


def test_normalize_price_row_takes_a_valid_row_and_splits_tags_on_spaces():
    result = normalize_price_row(VALID_ROW)
    assert result.tags == ['banana', 'fruit', 'multiple_words_tag']


def test_normalize_price_row_takes_a_valid_row_and_parses_the_date():
    result = normalize_price_row(VALID_ROW)
    assert result.date == datetime.strptime('2025-02-20', '%Y-%m-%d')


def test_normalize_price_row_takes_a_valid_row_and_converts_unit_price_to_decimal():
    result = normalize_price_row(VALID_ROW)
    assert result.unit_price == Decimal('0.4967')


def test_normalize_price_row_takes_a_row_without_currency_and_defaults_to_usd():
    result = normalize_price_row(VALID_ROW)
    assert result.currency == 'USD'


def test_normalize_price_row_takes_a_row_with_currency_and_uses_it():
    row = {**VALID_ROW, 'currency': 'EUR'}
    result = normalize_price_row(row)
    assert result.currency == 'EUR'


def test_normalize_price_row_takes_a_row_without_source_and_defaults_to_manual_input():
    result = normalize_price_row(VALID_ROW)
    assert result.source == 'manual input'


def test_normalize_price_row_takes_a_row_with_source_and_uses_it():
    row = {**VALID_ROW, 'source': 'CSV input'}
    result = normalize_price_row(row)
    assert result.source == 'CSV input'


def test_normalize_price_row_takes_a_row_with_an_invalid_unit_and_raises_invalid_price_row():
    row = {**VALID_ROW, 'unit': 'some invalid unit'}
    with pytest.raises(InvalidPriceRow):
        normalize_price_row(row)
