import math

from logic.geo.types import Location

MILES_PER_DEGREE = 69.0


class EuclideanDistanceCalculator:
    def distance_in_miles(self, origin: Location, destination: Location) -> float:
        delta_latitude = origin.latitude - destination.latitude
        delta_longitude = origin.longitude - destination.longitude
        degrees = math.sqrt(delta_latitude**2 + delta_longitude**2)
        return degrees * MILES_PER_DEGREE
