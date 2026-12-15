from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import PriceSnapshot, Product

from logic.cart_optimizer.optimizer import optimize_cart
from logic.cart_optimizer.types import ItemQuery, ShopPriceOffer, ShoppingRequest, TripConstraints
from logic.geo.types import Location
from logic.product_matching.types import MatchCandidate

from cart.constants import DEFAULT_ORIGIN
from cart.serializers import CartOptimizeRequestSerializer, OptimizedCartResultSerializer


def _fetch_candidates() -> list[MatchCandidate]:
    return [
        MatchCandidate(
            product_id=product.id,
            name=product.name,
            tags=[tag.name for tag in product.tags.all()],
        )
        for product in Product.objects.prefetch_related('tags').all()
    ]


def _fetch_offers() -> list[ShopPriceOffer]:
    snapshots = (
        PriceSnapshot.objects
        .filter(shop__isnull=False, shop__latitude__isnull=False, shop__longitude__isnull=False)
        .select_related('shop')
        .order_by('shop_id', '-date')
    )
    latest_snapshot_by_product_and_shop = {}
    for snapshot in snapshots:
        key = (snapshot.product_id, snapshot.shop_id)
        latest_snapshot_by_product_and_shop.setdefault(key, snapshot)

    return [
        ShopPriceOffer(
            product_id=snapshot.product_id,
            shop_id=snapshot.shop_id,
            shop_location=Location(
                latitude=float(snapshot.shop.latitude),
                longitude=float(snapshot.shop.longitude),
            ),
            unit_price=snapshot.unit_price,
            unit=snapshot.unit,
        )
        for snapshot in latest_snapshot_by_product_and_shop.values()
    ]


class CartOptimizeView(APIView):
    def post(self, request, *args, **kwargs):
        request_serializer = CartOptimizeRequestSerializer(data=request.data)
        request_serializer.is_valid(raise_exception=True)
        validated_data = request_serializer.validated_data

        origin_data = validated_data.get('origin')
        origin = Location(**origin_data) if origin_data else DEFAULT_ORIGIN

        shopping_request = ShoppingRequest(
            items=[ItemQuery(raw_text=text) for text in validated_data['items']],
            constraints=TripConstraints(
                max_stops=validated_data['max_stops'],
                max_distance_miles=validated_data['max_distance_miles'],
                origin=origin,
            ),
        )

        result = optimize_cart(shopping_request, _fetch_candidates(), _fetch_offers())

        return Response(OptimizedCartResultSerializer(result).data, status=status.HTTP_200_OK)
