import itertools
from decimal import Decimal

from logic.cart_optimizer.types import CartPlan, ItemQuery, PriceOption, ShopVisit


def find_candidate_plans(
    items: list[ItemQuery],
    matched_product_ids: dict[str, int],
    price_options: list[PriceOption],
    max_stops: int,
) -> list[CartPlan]:
    matched_items = [item for item in items if item.raw_text in matched_product_ids]
    unmatched_item_texts = [item.raw_text for item in items if item.raw_text not in matched_product_ids]

    if not matched_items:
        return []

    shop_ids = sorted({option.shop_id for option in price_options})
    max_subset_size = min(max_stops, len(shop_ids))

    plans = []
    for subset_size in range(1, max_subset_size + 1):
        for shop_subset in itertools.combinations(shop_ids, subset_size):
            plan = _build_plan(matched_items, unmatched_item_texts, matched_product_ids, price_options, set(shop_subset))
            if plan is not None:
                plans.append(plan)

    return plans


def _build_plan(
    matched_items: list[ItemQuery],
    unmatched_item_texts: list[str],
    matched_product_ids: dict[str, int],
    price_options: list[PriceOption],
    shop_subset: set[int],
) -> CartPlan | None:
    items_purchased_by_shop: dict[int, list[PriceOption]] = {}
    items_covered = []
    items_missing = list(unmatched_item_texts)

    for item in matched_items:
        product_id = matched_product_ids[item.raw_text]
        options_in_subset = [
            option
            for option in price_options
            if option.product_id == product_id and option.shop_id in shop_subset
        ]
        if not options_in_subset:
            items_missing.append(item.raw_text)
            continue
        cheapest_option = min(options_in_subset, key=lambda option: option.unit_price)
        items_purchased_by_shop.setdefault(cheapest_option.shop_id, []).append(cheapest_option)
        items_covered.append(item.raw_text)

    if not items_covered:
        return None

    visits = [
        ShopVisit(
            shop_id=shop_id,
            distance_miles=items_purchased[0].distance_miles,
            items_purchased=items_purchased,
        )
        for shop_id, items_purchased in items_purchased_by_shop.items()
    ]

    total_cost = sum((option.unit_price for visit in visits for option in visit.items_purchased), start=Decimal("0"))
    total_distance_miles = sum(visit.distance_miles for visit in visits)

    return CartPlan(
        visits=visits,
        total_cost=total_cost,
        total_distance_miles=total_distance_miles,
        items_covered=items_covered,
        items_missing=items_missing,
    )
