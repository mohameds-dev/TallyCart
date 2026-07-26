from logic.receipt_parsing.json_extraction import parse_json_dict_from_text

SAMPLE_TEXT_1 = 'Here is your json: ```json\n{\n  "store_name": "Prime Bazaar Med Center",\n  "store_address": "8403 ALMEDA RD #B\\nHOUSTON, TX 77054",\n  "receipt_datetime": "2025-04-08 19:00",\n  "items": [\n    {\n      "item": "Chicken Tenders",\n      "quantity": 1.43,\n      "unit": "lb",\n      "unit_price": 3.99,\n      "price": 5.71\n    }\n  ],\n  "total": 79.40\n}\n```\n'
SAMPLE_TEXT_2 = 'Here is your json: ```json\n{\n  "name": "John Doe",\n  "age": 30,\n  "city": "New York"\n}\n```\n'


def test_parse_json_dict_from_text_takes_wrapped_json_text_and_returns_a_dict():
    result = parse_json_dict_from_text(SAMPLE_TEXT_1)
    assert isinstance(result, dict)


def test_parse_json_dict_from_text_takes_sample_text_1_and_returns_dict_with_correct_keys():
    result = parse_json_dict_from_text(SAMPLE_TEXT_1)
    assert list(result.keys()) == ['store_name', 'store_address', 'receipt_datetime', 'items', 'total']


def test_parse_json_dict_from_text_takes_sample_text_2_and_returns_dict_with_correct_keys():
    result = parse_json_dict_from_text(SAMPLE_TEXT_2)
    assert list(result.keys()) == ['name', 'age', 'city']


def test_parse_json_dict_from_text_takes_unfenced_json_text_and_returns_a_dict():
    result = parse_json_dict_from_text('{"store_name": "SuperMart"}')
    assert result == {'store_name': 'SuperMart'}
