from logic.receipt_parsing.prompts import (
    create_prompt_to_fix_malformed_json,
    create_prompt_to_parse_ocr_text,
    create_prompt_to_revise_scanned_receipt,
)


def test_create_prompt_to_parse_ocr_text_takes_ocr_text_and_appends_it_to_the_prompt():
    result = create_prompt_to_parse_ocr_text('SuperMart\n$9.99')
    assert result.endswith('SuperMart\n$9.99')


def test_create_prompt_to_parse_ocr_text_takes_ocr_text_and_returns_a_string():
    result = create_prompt_to_parse_ocr_text('some ocr text')
    assert isinstance(result, str)


def test_create_prompt_to_revise_scanned_receipt_takes_ocr_text_and_parsed_data_and_includes_both():
    result = create_prompt_to_revise_scanned_receipt('original ocr text', '{"store_name": "SuperMart"}')
    assert 'original ocr text' in result
    assert '{"store_name": "SuperMart"}' in result


def test_create_prompt_to_parse_ocr_text_takes_ocr_text_and_describes_the_errors_field_as_a_string():
    result = create_prompt_to_parse_ocr_text('ocr text')
    assert '"errors": string' in result


def test_create_prompt_to_fix_malformed_json_takes_ocr_text_malformed_json_and_error_and_includes_all_three():
    result = create_prompt_to_fix_malformed_json(
        'original ocr text', '{"store_name": "SuperMart"', "Expecting ',' delimiter"
    )
    assert 'original ocr text' in result
    assert '{"store_name": "SuperMart"' in result
    assert "Expecting ',' delimiter" in result
