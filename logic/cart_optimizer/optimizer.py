from logic.cart_optimizer.combination_search import find_candidate_plans
from logic.cart_optimizer.scoring import rank_plans
from logic.cart_optimizer.types import OptimizedCartResult, PriceOption, ShopPriceOffer, ShoppingRequest
from logic.geo.calculator import DistanceCalculator
from logic.geo.factory import get_distance_calculator
from logic.product_matching.factory import get_product_matcher
from logic.product_matching.matcher import ProductMatcher
from logic.product_matching.types import MatchCandidate

DEFAULT_MATCH_SCORE_THRESHOLD = 0.4
DEFAULT_TOP_N_PLANS = 3


def _match_items_to_products(
    request: ShoppingRequest,
    candidates: list[MatchCandidate],
    matcher: ProductMatcher,
    match_score_threshold: float,
) -> dict[str, int]:
    matched_product_ids = {}
    for item in request.items:
        scored_matches = matcher.match(item.raw_text, candidates)
        best_match = scored_matches[0] if scored_matches else None
        if best_match is not None and best_match.score >= match_score_threshold:
            matched_product_ids[item.raw_text] = best_match.product_id
    return matched_product_ids


def _build_price_options(
    request: ShoppingRequest,
    offers: list[ShopPriceOffer],
    distance_calculator: DistanceCalculator,
) -> list[PriceOption]:
    price_options = [
        PriceOption(
            product_id=offer.product_id,
            shop_id=offer.shop_id,
            unit_price=offer.unit_price,
            unit=offer.unit,
            distance_miles=distance_calculator.distance_in_miles(request.constraints.origin, offer.shop_location),
        )
        for offer in offers
    ]
    return [
        option
        for option in price_options
        if option.distance_miles <= request.constraints.max_distance_miles
    ]


def optimize_cart(
    request: ShoppingRequest,
    candidates: list[MatchCandidate],
    offers: list[ShopPriceOffer],
    matcher: ProductMatcher | None = None,
    distance_calculator: DistanceCalculator | None = None,
    match_score_threshold: float = DEFAULT_MATCH_SCORE_THRESHOLD,
    top_n: int = DEFAULT_TOP_N_PLANS,
) -> OptimizedCartResult:
    matcher = matcher or get_product_matcher()
    distance_calculator = distance_calculator or get_distance_calculator()

    matched_product_ids = _match_items_to_products(request, candidates, matcher, match_score_threshold)
    price_options = _build_price_options(request, offers, distance_calculator)

    plans = find_candidate_plans(
        request.items,
        matched_product_ids,
        price_options,
        request.constraints.max_stops,
    )
    ranked_plans = rank_plans(plans)

    return OptimizedCartResult(plans=ranked_plans[:top_n])
