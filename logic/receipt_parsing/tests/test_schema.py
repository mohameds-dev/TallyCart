import pytest
from pydantic import ValidationError

from logic.receipt_parsing.schema import ReceiptDataSchema, ReceiptItemSchema


def test_receipt_data_schema_accepts_valid_ground_truth_structure():
    payload = {
        "store_name": "Prime Bazaar Med Center",
        "store_address": "8403 ALMEDA RD #B, HOUSTON; TX 77054",
        "receipt_datetime": "2025-01-11 19:37",
        "items": [
            {
                "item": "Beef Ground (Reg Qeema) (70/30)",
                "quantity": 1.19,
                "unit": "lb",
                "unit_price": 4.99,
                "price": 5.94,
            },
            {
                "item": "Pita Bread White or Brown",
                "quantity": 3,
                "unit": "ea",
                "unit_price": None,
                "price": 6.0,
            },
        ],
    }

    parsed = ReceiptDataSchema.model_validate(payload)

    assert parsed.store_name == "Prime Bazaar Med Center"
    assert parsed.currency == "USD"
    assert parsed.errors == ""
    assert len(parsed.items) == 2
    assert parsed.items[1].unit_price is None


def test_receipt_item_schema_rejects_negative_quantity():
    with pytest.raises(ValidationError):
        ReceiptItemSchema(item="Milk", quantity=-1, unit="ea", unit_price=3.0, price=3.0)


def test_receipt_data_schema_exports_json_schema_for_cli_flags():
    schema = ReceiptDataSchema.model_json_schema()
    assert schema["type"] == "object"
    assert "items" in schema["properties"]
