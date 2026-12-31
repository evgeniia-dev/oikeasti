from typing import Literal

from pydantic import BaseModel

from app.aggregation import aggregate_evidence, extract_domain
from app.independence import IndependenceAssessment


class InvestigationDecision(BaseModel):
    decision: Literal[
        "sufficient",
        "conflicting",
        "insufficient",
        "independence_unconfirmed",
    ]
    stance: Literal["supports", "contradicts"] | None
    needs_more_evidence: bool
    independent_pairs: list[tuple[int, int]]
    reasoning: str


def make_decision(
    evidence: list[dict],
    independence: IndependenceAssessment,
) -> InvestigationDecision:

    aggregation = aggregate_evidence(evidence)

    if aggregation.conflicting_evidence:
        return InvestigationDecision(
            decision="conflicting",
            stance=None,
            needs_more_evidence=True,
            independent_pairs=[],
            reasoning="Eligible sources provide conflicting evidence.",
        )

    if aggregation.needs_more_evidence:
        return InvestigationDecision(
            decision="insufficient",
            stance=None,
            needs_more_evidence=True,
            independent_pairs=[],
            reasoning="Fewer than two eligible domains agree.",
        )

    independent_pairs = []

    for relationship in independence.relationships:
        if relationship.relationship != "independent":
            continue

        a = relationship.source_a
        b = relationship.source_b

        if not (1 <= a <= len(evidence) and 1 <= b <= len(evidence)):
            raise ValueError("Invalid source ID")

        source_a = evidence[a - 1]
        source_b = evidence[b - 1]

        if extract_domain(source_a["url"]) == extract_domain(source_b["url"]):
            continue

        pair = aggregate_evidence([source_a, source_b])

        if pair.needs_more_evidence:
            continue

        independent_pairs.append((a, b))

    if not independent_pairs:
        return InvestigationDecision(
            decision="independence_unconfirmed",
            stance=None,
            needs_more_evidence=True,
            independent_pairs=[],
            reasoning="Independent confirmation could not be established.",
        )

    stance = (
        "supports"
        if aggregation.supporting_domains
        else "contradicts"
    )

    return InvestigationDecision(
        decision="sufficient",
        stance=stance,
        needs_more_evidence=False,
        independent_pairs=independent_pairs,
        reasoning="At least two independent eligible sources agree.",
    )