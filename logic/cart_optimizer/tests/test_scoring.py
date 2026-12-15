from decimal import Decimal

from logic.cart_optimizer.scoring import rank_plans
from logic.cart_optimizer.types import CartPlan, ShopVisit


def _visit(shop_id: int, distance_miles: float) -> ShopVisit:
    return ShopVisit(shop_id=shop_id, distance_miles=distance_miles, items_purchased=[])


def test_rank_plans_takes_plans_with_different_coverage_and_ranks_more_coverage_first():
    cheap_but_incomplete = CartPlan(
        visits=[_visit(1, 1.0)],
        total_cost=Decimal("5.00"),
        total_distance_miles=1.0,
        items_covered=["milk"],
        items_missing=["tomatoes"],
    )
    pricier_but_complete = CartPlan(
        visits=[_visit(1, 1.0)],
        total_cost=Decimal("20.00"),
        total_distance_miles=1.0,
        items_covered=["milk", "tomatoes"],
        items_missing=[],
    )

    result = rank_plans([cheap_but_incomplete, pricier_but_complete])

    assert result[0] is pricier_but_complete


def test_rank_plans_takes_plans_with_equal_coverage_and_ranks_cheaper_cost_first():
    expensive = CartPlan(
        visits=[_visit(1, 1.0)],
        total_cost=Decimal("20.00"),
        total_distance_miles=1.0,
        items_covered=["milk"],
        items_missing=[],
    )
    cheap = CartPlan(
        visits=[_visit(1, 1.0)],
        total_cost=Decimal("5.00"),
        total_distance_miles=1.0,
        items_covered=["milk"],
        items_missing=[],
    )

    result = rank_plans([expensive, cheap])

    assert result[0] is cheap


def test_rank_plans_takes_plans_with_equal_coverage_and_cost_and_ranks_shorter_distance_first():
    far = CartPlan(
        visits=[_visit(1, 5.0)],
        total_cost=Decimal("5.00"),
        total_distance_miles=5.0,
        items_covered=["milk"],
        items_missing=[],
    )
    near = CartPlan(
        visits=[_visit(1, 1.0)],
        total_cost=Decimal("5.00"),
        total_distance_miles=1.0,
        items_covered=["milk"],
        items_missing=[],
    )

    result = rank_plans([far, near])

    assert result[0] is near


def test_rank_plans_takes_plans_tied_on_coverage_cost_and_distance_and_ranks_fewer_stops_first():
    two_stops = CartPlan(
        visits=[_visit(1, 1.0), _visit(2, 0.0)],
        total_cost=Decimal("5.00"),
        total_distance_miles=1.0,
        items_covered=["milk"],
        items_missing=[],
    )
    one_stop = CartPlan(
        visits=[_visit(1, 1.0)],
        total_cost=Decimal("5.00"),
        total_distance_miles=1.0,
        items_covered=["milk"],
        items_missing=[],
    )

    result = rank_plans([two_stops, one_stop])

    assert result[0] is one_stop
