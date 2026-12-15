import pytest

from logic.product_matching.factory import MATCHER_PROVIDER_ENV_VAR, get_product_matcher
from logic.product_matching.word_similarity_matcher import WordSimilarityMatcher


def test_get_product_matcher_takes_no_env_var_and_returns_word_similarity_matcher(monkeypatch):
    monkeypatch.delenv(MATCHER_PROVIDER_ENV_VAR, raising=False)

    result = get_product_matcher()

    assert isinstance(result, WordSimilarityMatcher)


def test_get_product_matcher_takes_word_similarity_env_var_and_returns_word_similarity_matcher(monkeypatch):
    monkeypatch.setenv(MATCHER_PROVIDER_ENV_VAR, "word_similarity")

    result = get_product_matcher()

    assert isinstance(result, WordSimilarityMatcher)


def test_get_product_matcher_takes_an_unknown_provider_and_raises_value_error(monkeypatch):
    monkeypatch.setenv(MATCHER_PROVIDER_ENV_VAR, "embeddings")

    with pytest.raises(ValueError):
        get_product_matcher()
