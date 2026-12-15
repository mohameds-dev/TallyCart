from logic.geo.euclidean_calculator import EuclideanDistanceCalculator
from logic.geo.types import Location


def test_distance_in_miles_takes_the_same_location_twice_and_returns_zero():
    calculator = EuclideanDistanceCalculator()
    location = Location(latitude=40.0, longitude=-74.0)

    result = calculator.distance_in_miles(location, location)

    assert result == 0.0


def test_distance_in_miles_takes_one_degree_of_latitude_apart_and_returns_sixty_nine_miles():
    calculator = EuclideanDistanceCalculator()
    origin = Location(latitude=40.0, longitude=-74.0)
    destination = Location(latitude=41.0, longitude=-74.0)

    result = calculator.distance_in_miles(origin, destination)

    assert result == 69.0


def test_distance_in_miles_takes_a_three_four_five_triangle_and_returns_the_hypotenuse_in_miles():
    calculator = EuclideanDistanceCalculator()
    origin = Location(latitude=0.0, longitude=0.0)
    destination = Location(latitude=3.0, longitude=4.0)

    result = calculator.distance_in_miles(origin, destination)

    assert result == 5.0 * 69.0


def test_distance_in_miles_takes_locations_in_either_order_and_returns_the_same_result():
    calculator = EuclideanDistanceCalculator()
    location_a = Location(latitude=40.0, longitude=-74.0)
    location_b = Location(latitude=34.0, longitude=-118.0)

    assert calculator.distance_in_miles(location_a, location_b) == calculator.distance_in_miles(
        location_b, location_a
    )
