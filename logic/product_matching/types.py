from dataclasses import dataclass, field


@dataclass(frozen=True)
class MatchCandidate:
    product_id: int
    name: str
    tags: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ScoredMatch:
    product_id: int
    query: str
    score: float
