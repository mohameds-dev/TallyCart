from typing import Protocol

from logic.geo.types import Location


class DistanceCalculator(Protocol):
    def distance_in_miles(self, origin: Location, destination: Location) -> float: ...
