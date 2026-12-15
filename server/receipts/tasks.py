import logging

from logic.receipt_parsing.context import ShopHint
from logic.receipt_parsing.pipeline import analyze_receipt_sync
from shops.models import Shop

from .ingestion import ingest_receipt_data
from .models import ReceiptScan

logger = logging.getLogger(__name__)


def process_receipt_scan(
    scan_id: int,
    runner=None,
    enhance: bool = False,
    ingest: bool = True,
) -> ReceiptScan:
    """Run the agentic receipt pipeline for a ReceiptScan and persist structured results."""
    scan = ReceiptScan.objects.get(id=scan_id)
    scan.status = "processing"
    scan.save(update_fields=["status", "updated_at"])

    known_shops = [ShopHint(name=shop.name, address=shop.address) for shop in Shop.objects.all()]

    try:
        result = analyze_receipt_sync(
            scan.image.path,
            runner=runner,
            known_shops=known_shops,
            enhance=enhance,
        )
        scan.receipt_data = result.receipt_data.model_dump()
        if ingest:
            ingest_receipt_data(result.receipt_data)
        scan.status = "completed"
    except Exception:
        logger.exception("Error processing receipt scan_id=%s", scan_id)
        scan.status = "failed"
        raise
    finally:
        scan.save()

    return scan
