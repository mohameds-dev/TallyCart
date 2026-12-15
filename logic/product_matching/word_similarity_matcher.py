import difflib

from logic.product_matching.types import MatchCandidate, ScoredMatch


def _similarity_ratio(query: str, candidate_text: str) -> float:
    return difflib.SequenceMatcher(None, query, candidate_text.lower()).ratio()


class WordSimilarityMatcher:
    def match(self, query: str, candidates: list[MatchCandidate]) -> list[ScoredMatch]:
        normalized_query = query.strip().lower()
        scored_matches = [
            ScoredMatch(
                product_id=candidate.product_id,
                query=query,
                score=max(
                    _similarity_ratio(normalized_query, candidate.name),
                    *(_similarity_ratio(normalized_query, tag) for tag in candidate.tags),
                    0.0,
                ),
            )
            for candidate in candidates
        ]
        return sorted(scored_matches, key=lambda scored_match: scored_match.score, reverse=True)
