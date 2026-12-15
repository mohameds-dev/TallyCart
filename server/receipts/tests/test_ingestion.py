from datetime import date
from decimal import Decimal

from django.test import TestCase

from logic.receipt_parsing.schema import ReceiptDataSchema
from products.models import PriceSnapshot, Product, Tag
from receipts.ingestion import ingest_receipt_data
from shops.models import Shop


class ReceiptIngestionTests(TestCase):
    def test_ingests_shop_products_tags_and_price_snapshots(self):
        schema = ReceiptDataSchema.model_validate({
            "store_name": "Prime Bazaar Med Center",
            "store_address": "8403 ALMEDA RD #B, HOUSTON; TX 77054",
            "receipt_datetime": "2025-01-11 19:37",
            "currency": "USD",
            "items": [
                {
                    "item": "Beef Ground (70/30)",
                    "quantity": 1.19,
                    "unit": "lb",
                    "unit_price": 4.99,
                    "price": 5.94,
                    "tags": ["beef", "meat"],
                },
                {
                    "item": "Pita Bread",
                    "quantity": 3,
                    "unit": "ea",
                    "unit_price": None,
                    "price": 6.00,
                },
            ],
        })

        summary = ingest_receipt_data(schema)

        self.assertEqual(Shop.objects.count(), 1)
        shop = Shop.objects.first()
        self.assertEqual(shop.name, "Prime Bazaar Med Center")
        self.assertEqual(Product.objects.count(), 2)
        self.assertEqual(Tag.objects.count(), 2)
        self.assertEqual(PriceSnapshot.objects.count(), 2)
        self.assertEqual(summary.snapshots_created, 2)

        pita = Product.objects.get(name="Pita Bread")
        pita_snapshot = PriceSnapshot.objects.get(product=pita)
        self.assertEqual(pita_snapshot.unit_price, Decimal("2.0000"))
        self.assertEqual(pita_snapshot.date, date(2025, 1, 11))
        self.assertEqual(pita_snapshot.shop, shop)

    def test_skips_duplicate_snapshots_idempotently(self):
        payload = {
            "store_name": "Aldi",
            "receipt_datetime": "2025-02-15 10:00",
            "items": [{"item": "Milk", "quantity": 1, "unit": "ea", "unit_price": 3.25, "price": 3.25}],
        }

        first = ingest_receipt_data(payload)
        second = ingest_receipt_data(payload)

        self.assertEqual(first.snapshots_created, 1)
        self.assertEqual(second.snapshots_created, 0)
        self.assertEqual(second.snapshots_skipped, 1)
        self.assertEqual(PriceSnapshot.objects.count(), 1)

    def test_handles_missing_store_name_and_skips_items_without_price(self):
        payload = {
            "store_name": None,
            "receipt_datetime": None,
            "items": [
                {"item": "Mystery Item", "quantity": 1, "unit": "ea", "unit_price": None, "price": None},
                {"item": "Apples", "quantity": 2, "unit": "lb", "unit_price": 1.50, "price": 3.00},
            ],
        }

        summary = ingest_receipt_data(payload)

        self.assertIsNone(summary.shop_id)
        self.assertEqual(Shop.objects.count(), 0)
        self.assertEqual(PriceSnapshot.objects.count(), 1)
        snapshot = PriceSnapshot.objects.first()
        self.assertIsNone(snapshot.shop)
        self.assertEqual(snapshot.product.name, "Apples")
