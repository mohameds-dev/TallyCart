from datetime import datetime
from decimal import Decimal

import pytest

from logic.catalog_pricing.normalization import (
    convert_price_to_float,
    format_date,
    normalize_and_match_unit,
    validate_unit,
)


def test_format_date_takes_a_csv_date_string_and_returns_a_date_object():
    assert format_date('2/20/2025') == datetime.strptime('2025-02-20', '%Y-%m-%d')


def test_convert_price_to_float_takes_a_dollar_string_and_returns_a_decimal():
    assert convert_price_to_float('$1.49') == Decimal('1.49')


def test_validate_unit_takes_an_invalid_unit_and_raises_value_error():
    with pytest.raises(ValueError):
        validate_unit('some invalid unit')


def test_validate_unit_takes_a_wrong_case_unit_and_raises_value_error():
    with pytest.raises(ValueError):
        validate_unit('Lb')


@pytest.mark.parametrize('unit', ['lb', 'oz', 'gal', 'ea', 'g', 'kg', 'ml', 'l'])
def test_validate_unit_takes_a_known_unit_and_returns_none(unit):
    assert validate_unit(unit) is None


def test_normalize_and_match_unit_takes_a_known_unit_and_returns_it_unchanged():
    assert normalize_and_match_unit('lb') == 'lb'


def test_normalize_and_match_unit_takes_a_close_misspelling_and_returns_the_closest_known_unit():
    assert normalize_and_match_unit('Ib') == 'lb'


def test_normalize_and_match_unit_takes_an_unmatchable_unit_and_returns_it_unchanged():
    assert normalize_and_match_unit('xyz123') == 'xyz123'
