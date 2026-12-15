import os

from logic.product_matching.matcher import ProductMatcher
from logic.product_matching.word_similarity_matcher import WordSimilarityMatcher

MATCHER_PROVIDER_ENV_VAR = "MATCHER_PROVIDER"
DEFAULT_MATCHER_PROVIDER = "word_similarity"


def get_product_matcher() -> ProductMatcher:
    provider = os.environ.get(MATCHER_PROVIDER_ENV_VAR, DEFAULT_MATCHER_PROVIDER)
    if provider == "word_similarity":
        return WordSimilarityMatcher()
    raise ValueError(f"Unknown {MATCHER_PROVIDER_ENV_VAR}: {provider}")
