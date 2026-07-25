import logging

from celery import shared_task

from logic.llm.factory import get_llm_client
from logic.ocr.factory import get_ocr_engine
from logic.receipt_parsing.pipeline import process_receipt

from .models import ReceiptScan

logger = logging.getLogger(__name__)


@shared_task
def process_receipt_task(scan_id):
    scan = ReceiptScan.objects.get(id=scan_id)
    scan.status = 'processing'
    scan.save()
    try:
        result = process_receipt(scan.image.path, get_ocr_engine(), get_llm_client())
        scan.ocr_text = result.ocr_text
        scan.receipt_data = result.receipt_data
        scan.status = 'completed'
    except Exception:
        logger.exception("Error processing receipt scan_id=%s", scan_id)
        scan.status = 'failed'
        raise
    finally:
        scan.save()
