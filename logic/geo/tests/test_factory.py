import pytest

from logic.geo.euclidean_calculator import EuclideanDistanceCalculator
from logic.geo.factory import GEO_PROVIDER_ENV_VAR, get_distance_calculator


def test_get_distance_calculator_takes_no_env_var_and_returns_euclidean_calculator(monkeypatch):
    monkeypatch.delenv(GEO_PROVIDER_ENV_VAR, raising=False)

    result = get_distance_calculator()

    assert isinstance(result, EuclideanDistanceCalculator)


def test_get_distance_calculator_takes_euclidean_env_var_and_returns_euclidean_calculator(monkeypatch):
    monkeypatch.setenv(GEO_PROVIDER_ENV_VAR, "euclidean")

    result = get_distance_calculator()

    assert isinstance(result, EuclideanDistanceCalculator)


def test_get_distance_calculator_takes_an_unknown_provider_and_raises_value_error(monkeypatch):
    monkeypatch.setenv(GEO_PROVIDER_ENV_VAR, "google_maps")

    with pytest.raises(ValueError):
        get_distance_calculator()
