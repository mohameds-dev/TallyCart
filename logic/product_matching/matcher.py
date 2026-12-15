from typing import Protocol

from logic.product_matching.types import MatchCandidate, ScoredMatch


class ProductMatcher(Protocol):
    def match(self, query: str, candidates: list[MatchCandidate]) -> list[ScoredMatch]: ...
