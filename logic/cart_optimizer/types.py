from dataclasses import dataclass
from decimal import Decimal

from logic.geo.types import Location


@dataclass(frozen=True)
class ItemQuery:
    raw_text: str


@dataclass(frozen=True)
class TripConstraints:
    max_stops: int
    max_distance_miles: float
    origin: Location


@dataclass(frozen=True)
class ShoppingRequest:
    items: list[ItemQuery]
    constraints: TripConstraints


@dataclass(frozen=True)
class ShopPriceOffer:
    product_id: int
    shop_id: int
    shop_location: Location
    unit_price: Decimal
    unit: str


@dataclass(frozen=True)
class PriceOption:
    product_id: int
    shop_id: int
    unit_price: Decimal
    unit: str
    distance_miles: float


@dataclass(frozen=True)
class ShopVisit:
    shop_id: int
    distance_miles: float
    items_purchased: list[PriceOption]


@dataclass(frozen=True)
class CartPlan:
    visits: list[ShopVisit]
    total_cost: Decimal
    total_distance_miles: float
    items_covered: list[str]
    items_missing: list[str]


@dataclass(frozen=True)
class OptimizedCartResult:
    plans: list[CartPlan]
