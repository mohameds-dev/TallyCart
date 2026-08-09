import json
from unittest.mock import MagicMock

import pytest

from logic.ocr.errors import NoTextDetectedError
from logic.receipt_parsing.pipeline import (
    ParsedReceipt,
    parse_receipt,
    parse_receipt_json_with_one_retry,
    process_receipt,
    revise_receipt,
)


def test_parse_receipt_takes_ocr_text_and_an_llm_client_and_returns_the_llm_response():
    llm_client = MagicMock()
    llm_client.generate.return_value = '{"store_name": "SuperMart"}'

    result = parse_receipt('some ocr text', llm_client)

    assert result == '{"store_name": "SuperMart"}'


def test_parse_receipt_takes_ocr_text_and_calls_generate_with_a_prompt_containing_it():
    llm_client = MagicMock()
    llm_client.generate.return_value = '{}'

    parse_receipt('some ocr text', llm_client)

    prompt_used = llm_client.generate.call_args[0][0]
    assert 'some ocr text' in prompt_used


def test_revise_receipt_takes_ocr_text_and_parsed_receipt_and_returns_the_llm_response():
    llm_client = MagicMock()
    llm_client.generate.return_value = '{"store_name": "SuperMart", "errors": ""}'

    result = revise_receipt('some ocr text', '{"store_name": "SuperMart"}', llm_client)

    assert result == '{"store_name": "SuperMart", "errors": ""}'


def test_revise_receipt_takes_ocr_text_and_parsed_receipt_and_calls_generate_with_a_prompt_containing_both():
    llm_client = MagicMock()
    llm_client.generate.return_value = '{}'

    revise_receipt('original ocr text', '{"store_name": "SuperMart"}', llm_client)

    prompt_used = llm_client.generate.call_args[0][0]
    assert 'original ocr text' in prompt_used
    assert '{"store_name": "SuperMart"}' in prompt_used


def test_process_receipt_takes_an_image_path_ocr_engine_and_llm_client_and_returns_a_parsed_receipt_dict():
    ocr_engine = MagicMock()
    ocr_engine.extract_text.return_value = 'raw ocr text'
    llm_client = MagicMock()
    llm_client.generate.side_effect = ['{"store_name": "SuperMart"}', '{"store_name": "SuperMart", "errors": ""}']

    result = process_receipt('receipt.jpg', ocr_engine, llm_client)

    assert result == ParsedReceipt(
        ocr_text='raw ocr text',
        receipt_data={'store_name': 'SuperMart', 'errors': ''},
    )


def test_process_receipt_takes_an_image_path_and_calls_extract_text_with_it():
    ocr_engine = MagicMock()
    ocr_engine.extract_text.return_value = 'raw ocr text'
    llm_client = MagicMock()
    llm_client.generate.return_value = '{}'

    process_receipt('receipt.jpg', ocr_engine, llm_client)

    ocr_engine.extract_text.assert_called_once_with('receipt.jpg')


def test_process_receipt_takes_ocr_and_llm_mocks_and_calls_generate_twice_for_parse_then_revise():
    ocr_engine = MagicMock()
    ocr_engine.extract_text.return_value = 'raw ocr text'
    llm_client = MagicMock()
    llm_client.generate.return_value = '{}'

    process_receipt('receipt.jpg', ocr_engine, llm_client)

    assert llm_client.generate.call_count == 2


def test_process_receipt_takes_an_ocr_engine_that_detects_no_text_and_returns_a_no_text_error_without_calling_the_llm():
    ocr_engine = MagicMock()
    ocr_engine.extract_text.side_effect = NoTextDetectedError('No text detected in image')
    llm_client = MagicMock()

    result = process_receipt('receipt.jpg', ocr_engine, llm_client)

    assert result == ParsedReceipt(ocr_text='', receipt_data={'items': [], 'errors': 'No text detected in image'})
    llm_client.generate.assert_not_called()


def test_parse_receipt_json_with_one_retry_takes_well_formed_json_and_returns_it_without_calling_the_llm():
    llm_client = MagicMock()

    result = parse_receipt_json_with_one_retry('ocr text', '{"a": 1}', llm_client)

    assert result == {'a': 1}
    llm_client.generate.assert_not_called()


def test_parse_receipt_json_with_one_retry_takes_malformed_json_and_retries_with_the_error_ocr_text_and_malformed_json():
    llm_client = MagicMock()
    llm_client.generate.return_value = '{"a": 1}'

    result = parse_receipt_json_with_one_retry('original ocr text', '{"a": 1', llm_client)

    assert result == {'a': 1}
    retry_prompt = llm_client.generate.call_args[0][0]
    assert 'original ocr text' in retry_prompt
    assert '{"a": 1' in retry_prompt
    assert 'Expecting' in retry_prompt


def test_parse_receipt_json_with_one_retry_takes_json_still_malformed_after_the_retry_and_raises():
    llm_client = MagicMock()
    llm_client.generate.return_value = '{"a": 1'

    with pytest.raises(json.JSONDecodeError):
        parse_receipt_json_with_one_retry('ocr text', '{"a": 1', llm_client)


def test_process_receipt_takes_malformed_revised_json_and_retries_once_to_get_a_valid_receipt():
    ocr_engine = MagicMock()
    ocr_engine.extract_text.return_value = 'raw ocr text'
    llm_client = MagicMock()
    llm_client.generate.side_effect = [
        '{"store_name": "SuperMart"}',
        '{"store_name": "SuperMart"',
        '{"store_name": "SuperMart"}',
    ]

    result = process_receipt('receipt.jpg', ocr_engine, llm_client)

    assert result == ParsedReceipt(ocr_text='raw ocr text', receipt_data={'store_name': 'SuperMart'})
    assert llm_client.generate.call_count == 3


def test_process_receipt_takes_revised_json_still_malformed_after_the_retry_and_raises():
    ocr_engine = MagicMock()
    ocr_engine.extract_text.return_value = 'raw ocr text'
    llm_client = MagicMock()
    llm_client.generate.side_effect = [
        '{"store_name": "SuperMart"}',
        '{"store_name": "SuperMart"',
        '{"store_name": "SuperMart"',
    ]

    with pytest.raises(json.JSONDecodeError):
        process_receipt('receipt.jpg', ocr_engine, llm_client)

    assert llm_client.generate.call_count == 3
