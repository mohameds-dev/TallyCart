from django.test import TestCase
from ..tasks import process_receipt_task
from ..models import ReceiptScan
from unittest.mock import patch
from logic.receipt_parsing.pipeline import ParsedReceipt

PATCH_PROCESS_RECEIPT = 'receipts.tasks.process_receipt'


class ProcessReceiptTaskTests(TestCase):
    def setUp(self):
        self.scan = ReceiptScan.objects.create(image='test_image.jpg')

    def test_sets_status_to_completed(self):
        with patch(PATCH_PROCESS_RECEIPT, return_value=ParsedReceipt(ocr_text='ocr text', receipt_data='{}')):
            process_receipt_task(self.scan.pk)
        self.scan.refresh_from_db()
        self.assertEqual(self.scan.status, 'completed')

    def test_calls_process_receipt_with_the_scan_image_path(self):
        with patch(PATCH_PROCESS_RECEIPT, return_value=ParsedReceipt(ocr_text='ocr text', receipt_data='{}')) as mock_process:
            process_receipt_task(self.scan.pk)
        self.assertEqual(mock_process.call_args[0][0], self.scan.image.path)

    def test_sets_ocr_text_from_result(self):
        with patch(PATCH_PROCESS_RECEIPT, return_value=ParsedReceipt(ocr_text='Mocked OCR text', receipt_data='{}')):
            process_receipt_task(self.scan.pk)
        self.scan.refresh_from_db()
        self.assertEqual(self.scan.ocr_text, 'Mocked OCR text')

    def test_sets_receipt_data_from_result(self):
        with patch(PATCH_PROCESS_RECEIPT, return_value=ParsedReceipt(ocr_text='ocr', receipt_data='{"store_name": "SuperMart"}')):
            process_receipt_task(self.scan.pk)
        self.scan.refresh_from_db()
        self.assertEqual(self.scan.receipt_data, '{"store_name": "SuperMart"}')

    def test_sets_status_to_failed_and_reraises_when_process_receipt_raises(self):
        with patch(PATCH_PROCESS_RECEIPT, side_effect=Exception('Mocked exception')):
            with self.assertRaises(Exception):
                process_receipt_task(self.scan.pk)
        self.scan.refresh_from_db()
        self.assertEqual(self.scan.status, 'failed')
