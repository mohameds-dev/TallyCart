from decimal import Decimal

from logic.cart_optimizer.combination_search import find_candidate_plans
from logic.cart_optimizer.types import ItemQuery, PriceOption


def _price_option(product_id: int, shop_id: int, price: str, distance_miles: float = 1.0) -> PriceOption:
    return PriceOption(
        product_id=product_id,
        shop_id=shop_id,
        unit_price=Decimal(price),
        unit="unit",
        distance_miles=distance_miles,
    )


def test_find_candidate_plans_takes_no_matched_items_and_returns_no_plans():
    result = find_candidate_plans(
        items=[ItemQuery(raw_text="bicycle")],
        matched_product_ids={},
        price_options=[],
        max_stops=2,
    )

    assert result == []


def test_find_candidate_plans_takes_one_item_at_one_shop_and_returns_a_plan_covering_it():
    result = find_candidate_plans(
        items=[ItemQuery(raw_text="milk")],
        matched_product_ids={"milk": 1},
        price_options=[_price_option(product_id=1, shop_id=100, price="3.50")],
        max_stops=1,
    )

    assert len(result) == 1
    assert result[0].items_covered == ["milk"]
    assert result[0].items_missing == []
    assert result[0].total_cost == Decimal("3.50")


def test_find_candidate_plans_takes_an_unmatched_item_and_always_lists_it_as_missing():
    result = find_candidate_plans(
        items=[ItemQuery(raw_text="milk"), ItemQuery(raw_text="bicycle")],
        matched_product_ids={"milk": 1},
        price_options=[_price_option(product_id=1, shop_id=100, price="3.50")],
        max_stops=1,
    )

    assert all("bicycle" in plan.items_missing for plan in result)


def test_find_candidate_plans_takes_two_shops_with_max_stops_one_and_never_visits_both():
    result = find_candidate_plans(
        items=[ItemQuery(raw_text="milk"), ItemQuery(raw_text="tomatoes")],
        matched_product_ids={"milk": 1, "tomatoes": 2},
        price_options=[
            _price_option(product_id=1, shop_id=100, price="3.50"),
            _price_option(product_id=2, shop_id=200, price="2.00"),
        ],
        max_stops=1,
    )

    assert all(len(plan.visits) == 1 for plan in result)
    assert all(len(plan.items_covered) == 1 for plan in result)


def test_find_candidate_plans_takes_two_shops_with_max_stops_two_and_returns_a_plan_covering_both_items():
    result = find_candidate_plans(
        items=[ItemQuery(raw_text="milk"), ItemQuery(raw_text="tomatoes")],
        matched_product_ids={"milk": 1, "tomatoes": 2},
        price_options=[
            _price_option(product_id=1, shop_id=100, price="3.50"),
            _price_option(product_id=2, shop_id=200, price="2.00"),
        ],
        max_stops=2,
    )

    full_coverage_plans = [plan for plan in result if len(plan.items_covered) == 2]
    assert len(full_coverage_plans) == 1
    assert full_coverage_plans[0].total_cost == Decimal("5.50")


def test_find_candidate_plans_takes_the_same_item_at_two_shops_and_picks_the_cheaper_one():
    result = find_candidate_plans(
        items=[ItemQuery(raw_text="milk")],
        matched_product_ids={"milk": 1},
        price_options=[
            _price_option(product_id=1, shop_id=100, price="4.00"),
            _price_option(product_id=1, shop_id=200, price="2.50"),
        ],
        max_stops=2,
    )

    covering_plans = [plan for plan in result if "milk" in plan.items_covered]
    costs = {plan.total_cost for plan in covering_plans}

    assert min(costs) == Decimal("2.50")
    assert Decimal("4.00") in costs
