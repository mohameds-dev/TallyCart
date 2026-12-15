from unittest.mock import patch

from django.test import TestCase

from logic.receipt_parsing.pipeline import ReceiptAnalysisResult
from logic.receipt_parsing.schema import ReceiptDataSchema
from products.models import PriceSnapshot
from receipts.models import ReceiptScan
from receipts.tasks import process_receipt_scan

PATCH_ANALYZE = "receipts.tasks.analyze_receipt_sync"


class ProcessReceiptScanTests(TestCase):
    def setUp(self):
        self.scan = ReceiptScan.objects.create(image="test_image.jpg")
        self.sample_schema = ReceiptDataSchema.model_validate({
            "store_name": "SuperMart",
            "store_address": "123 Main St",
            "receipt_datetime": "2025-03-01 09:00",
            "items": [
                {"item": "Oat Milk", "quantity": 1, "unit": "ea", "unit_price": 4.50, "price": 4.50}
            ],
            "errors": "",
        })

    def test_sets_status_completed_stores_receipt_data_and_ingests_prices(self):
        fake_result = ReceiptAnalysisResult(
            receipt_data=self.sample_schema,
            raw_output="{}",
        )
        with patch(PATCH_ANALYZE, return_value=fake_result) as mock_analyze:
            process_receipt_scan(self.scan.pk)

        self.scan.refresh_from_db()
        self.assertEqual(self.scan.status, "completed")
        self.assertEqual(self.scan.receipt_data["store_name"], "SuperMart")
        self.assertEqual(mock_analyze.call_args[0][0], self.scan.image.path)
        self.assertEqual(PriceSnapshot.objects.count(), 1)

    def test_sets_status_to_failed_and_reraises_when_analysis_fails(self):
        with patch(PATCH_ANALYZE, side_effect=RuntimeError("CLI failed")):
            with self.assertRaises(RuntimeError):
                process_receipt_scan(self.scan.pk)

        self.scan.refresh_from_db()
        self.assertEqual(self.scan.status, "failed")
