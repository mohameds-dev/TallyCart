from dataclasses import dataclass

from logic.llm.client import LLMClient
from logic.ocr.engine import OCREngine
from logic.ocr.errors import NoTextDetectedError

from .json_extraction import parse_json_dict_from_text
from .prompts import create_prompt_to_parse_ocr_text, create_prompt_to_revise_scanned_receipt


@dataclass
class ParsedReceipt:
    ocr_text: str
    receipt_data: dict


def parse_receipt(ocr_text: str, llm_client: LLMClient) -> str:
    prompt = create_prompt_to_parse_ocr_text(ocr_text)
    return llm_client.generate(prompt)


def revise_receipt(ocr_text: str, parsed_receipt: str, llm_client: LLMClient) -> str:
    prompt = create_prompt_to_revise_scanned_receipt(ocr_text, parsed_receipt)
    return llm_client.generate(prompt)


def process_receipt(image_path: str, ocr_engine: OCREngine, llm_client: LLMClient) -> ParsedReceipt:
    try:
        ocr_text = ocr_engine.extract_text(image_path)
    except NoTextDetectedError:
        return ParsedReceipt(ocr_text='', receipt_data={'items': [], 'errors': 'No text detected in image'})

    inferred_receipt = parse_receipt(ocr_text, llm_client)
    revised_receipt = revise_receipt(ocr_text, inferred_receipt, llm_client)
    receipt_data = parse_json_dict_from_text(revised_receipt)
    return ParsedReceipt(ocr_text=ocr_text, receipt_data=receipt_data)
