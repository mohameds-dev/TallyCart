from datetime import datetime
from decimal import Decimal

from rapidfuzz import fuzz, process


def format_date(date_string):
    return datetime.strptime(date_string, '%m/%d/%Y')


def convert_price_to_float(price_string):
    return Decimal(price_string.replace('$', ''))


def validate_unit(unit):
    if unit not in ['lb', 'oz', 'gal', 'ea', 'g', 'kg', 'ml', 'l']:
        raise ValueError(f"Invalid unit: {unit}")


def normalize_and_match_unit(unit):
    KNOWN_UNITS = ['lb', 'g', 'kg', 'oz', 'ml', 'l', 'ea']
    unit = unit.lower()
    KNOWN_UNITS_LOWER = [u.lower() for u in KNOWN_UNITS]
    match, score, _ = process.extractOne(unit, KNOWN_UNITS_LOWER, scorer=fuzz.ratio)

    return match if score >= 50 else unit
