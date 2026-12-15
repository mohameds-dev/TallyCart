from logic.product_matching.types import MatchCandidate
from logic.product_matching.word_similarity_matcher import WordSimilarityMatcher


def test_match_takes_a_query_matching_a_candidate_name_and_returns_a_high_score():
    matcher = WordSimilarityMatcher()
    candidates = [MatchCandidate(product_id=1, name="Tomatoes", tags=[])]

    result = matcher.match("tomatoes", candidates)

    assert result[0].product_id == 1
    assert result[0].score == 1.0


def test_match_takes_a_query_matching_a_candidate_tag_and_returns_a_high_score():
    matcher = WordSimilarityMatcher()
    candidates = [MatchCandidate(product_id=1, name="Whole Milk", tags=["milk", "dairy"])]

    result = matcher.match("milk", candidates)

    assert result[0].product_id == 1
    assert result[0].score == 1.0


def test_match_takes_a_query_and_returns_results_sorted_by_score_descending():
    matcher = WordSimilarityMatcher()
    candidates = [
        MatchCandidate(product_id=1, name="Bananas", tags=[]),
        MatchCandidate(product_id=2, name="Tomatoes", tags=[]),
    ]

    result = matcher.match("tomatoes", candidates)

    assert [scored_match.product_id for scored_match in result] == [2, 1]


def test_match_takes_a_candidate_with_no_tags_and_does_not_raise():
    matcher = WordSimilarityMatcher()
    candidates = [MatchCandidate(product_id=1, name="Tomatoes", tags=[])]

    result = matcher.match("tomatoes", candidates)

    assert len(result) == 1


def test_match_takes_an_unrelated_query_and_returns_a_low_score():
    matcher = WordSimilarityMatcher()
    candidates = [MatchCandidate(product_id=1, name="Tomatoes", tags=[])]

    result = matcher.match("bicycle", candidates)

    assert result[0].score < 0.4
