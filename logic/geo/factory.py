import os

from logic.geo.calculator import DistanceCalculator
from logic.geo.euclidean_calculator import EuclideanDistanceCalculator

GEO_PROVIDER_ENV_VAR = "GEO_PROVIDER"
DEFAULT_GEO_PROVIDER = "euclidean"


def get_distance_calculator() -> DistanceCalculator:
    provider = os.environ.get(GEO_PROVIDER_ENV_VAR, DEFAULT_GEO_PROVIDER)
    if provider == "euclidean":
        return EuclideanDistanceCalculator()
    raise ValueError(f"Unknown {GEO_PROVIDER_ENV_VAR}: {provider}")
