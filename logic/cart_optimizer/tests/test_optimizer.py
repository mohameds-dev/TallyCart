from decimal import Decimal

from logic.cart_optimizer.optimizer import optimize_cart
from logic.cart_optimizer.types import ItemQuery, ShopPriceOffer, ShoppingRequest, TripConstraints
from logic.geo.types import Location
from logic.product_matching.types import MatchCandidate

ORIGIN = Location(latitude=0.0, longitude=0.0)


def _offer(product_id: int, shop_id: int, price: str, shop_location: Location) -> ShopPriceOffer:
    return ShopPriceOffer(
        product_id=product_id,
        shop_id=shop_id,
        shop_location=shop_location,
        unit_price=Decimal(price),
        unit="unit",
    )


def test_optimize_cart_takes_a_matching_item_within_range_and_returns_a_covering_plan():
    request = ShoppingRequest(
        items=[ItemQuery(raw_text="tomatoes")],
        constraints=TripConstraints(max_stops=1, max_distance_miles=10.0, origin=ORIGIN),
    )
    candidates = [MatchCandidate(product_id=1, name="Tomatoes", tags=[])]
    offers = [_offer(1, 100, "2.99", Location(latitude=0.01, longitude=0.0))]

    result = optimize_cart(request, candidates, offers)

    assert len(result.plans) == 1
    assert result.plans[0].items_covered == ["tomatoes"]


def test_optimize_cart_takes_a_shop_beyond_max_distance_and_excludes_it():
    request = ShoppingRequest(
        items=[ItemQuery(raw_text="tomatoes")],
        constraints=TripConstraints(max_stops=1, max_distance_miles=1.0, origin=ORIGIN),
    )
    candidates = [MatchCandidate(product_id=1, name="Tomatoes", tags=[])]
    offers = [_offer(1, 100, "2.99", Location(latitude=5.0, longitude=0.0))]

    result = optimize_cart(request, candidates, offers)

    assert result.plans == []


def test_optimize_cart_takes_a_query_with_no_matching_candidate_and_returns_no_plans():
    request = ShoppingRequest(
        items=[ItemQuery(raw_text="bicycle")],
        constraints=TripConstraints(max_stops=1, max_distance_miles=10.0, origin=ORIGIN),
    )
    candidates = [MatchCandidate(product_id=1, name="Tomatoes", tags=[])]
    offers = [_offer(1, 100, "2.99", Location(latitude=0.01, longitude=0.0))]

    result = optimize_cart(request, candidates, offers)

    assert result.plans == []


def test_optimize_cart_takes_more_matched_items_than_top_n_and_still_returns_at_most_top_n_plans():
    request = ShoppingRequest(
        items=[ItemQuery(raw_text="tomatoes")],
        constraints=TripConstraints(max_stops=1, max_distance_miles=10.0, origin=ORIGIN),
    )
    candidates = [MatchCandidate(product_id=1, name="Tomatoes", tags=[])]
    offers = [
        _offer(1, shop_id, f"{shop_id}.00", Location(latitude=0.01, longitude=0.0))
        for shop_id in range(100, 110)
    ]

    result = optimize_cart(request, candidates, offers, top_n=2)

    assert len(result.plans) == 2
