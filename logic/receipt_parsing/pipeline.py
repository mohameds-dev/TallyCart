from dataclasses import dataclass

from logic.llm.client import LLMClient
from logic.ocr.engine import OCREngine

from .prompts import create_prompt_to_parse_ocr_text, create_prompt_to_revise_scanned_receipt


@dataclass
class ParsedReceipt:
    ocr_text: str
    receipt_data: str


def parse_receipt(ocr_text: str, llm_client: LLMClient) -> str:
    prompt = create_prompt_to_parse_ocr_text(ocr_text)
    return llm_client.generate(prompt)


def revise_receipt(ocr_text: str, parsed_receipt: str, llm_client: LLMClient) -> str:
    prompt = create_prompt_to_revise_scanned_receipt(ocr_text, parsed_receipt)
    return llm_client.generate(prompt)


def process_receipt(image_path: str, ocr_engine: OCREngine, llm_client: LLMClient) -> ParsedReceipt:
    ocr_text = ocr_engine.extract_text(image_path)
    parsed_receipt = parse_receipt(ocr_text, llm_client)
    receipt_data = revise_receipt(ocr_text, parsed_receipt, llm_client)
    return ParsedReceipt(ocr_text=ocr_text, receipt_data=receipt_data)
