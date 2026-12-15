from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from products.models import PriceSnapshot, Product
from shops.models import Shop

from cart.constants import DEFAULT_ORIGIN


class TestCartOptimizeView(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = reverse('cart-optimize')

    def test_post_takes_a_matching_item_within_range_and_returns_a_covering_plan(self):
        product = Product.objects.create(name="Tomatoes")
        shop = Shop.objects.create(
            name="Corner Store",
            latitude=DEFAULT_ORIGIN.latitude + 0.01,
            longitude=DEFAULT_ORIGIN.longitude,
        )
        PriceSnapshot.objects.create(product=product, shop=shop, unit_price=Decimal("2.99"))

        response = self.client.post(
            self.url,
            {"items": ["tomatoes"], "max_stops": 1, "max_distance_miles": 50},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['plans']), 1)
        self.assertEqual(response.data['plans'][0]['items_covered'], ["tomatoes"])

    def test_post_takes_a_shop_beyond_max_distance_and_returns_no_plans(self):
        product = Product.objects.create(name="Tomatoes")
        shop = Shop.objects.create(
            name="Far Away Store",
            latitude=DEFAULT_ORIGIN.latitude + 5.0,
            longitude=DEFAULT_ORIGIN.longitude,
        )
        PriceSnapshot.objects.create(product=product, shop=shop, unit_price=Decimal("2.99"))

        response = self.client.post(
            self.url,
            {"items": ["tomatoes"], "max_stops": 1, "max_distance_miles": 1},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['plans'], [])

    def test_post_takes_a_missing_required_field_and_returns_400(self):
        response = self.client.post(self.url, {"items": ["tomatoes"]}, format='json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_post_takes_an_explicit_origin_and_uses_it_instead_of_the_default(self):
        product = Product.objects.create(name="Tomatoes")
        shop = Shop.objects.create(name="Corner Store", latitude=10.0, longitude=10.0)
        PriceSnapshot.objects.create(product=product, shop=shop, unit_price=Decimal("2.99"))

        response = self.client.post(
            self.url,
            {
                "items": ["tomatoes"],
                "max_stops": 1,
                "max_distance_miles": 1,
                "origin": {"latitude": 10.0, "longitude": 10.0},
            },
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['plans']), 1)
