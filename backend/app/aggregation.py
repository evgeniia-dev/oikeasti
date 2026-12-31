from urllib.parse import urlparse

from pydantic import BaseModel


class AggregationResult(BaseModel):
    total_sources: int
    eligible_sources: int
    unique_domains: int
    supporting_domains: list[str]
    contradicting_domains: list[str]
    conflicting_evidence: bool
    needs_more_evidence: bool


def extract_domain(url: str) -> str:
    domain = urlparse(url).hostname or ""

    return domain.lower().removeprefix("www.")


def aggregate_evidence(
    evidence: list[dict],
) -> AggregationResult:

    supporting_domains = set()
    contradicting_domains = set()
    eligible_sources = 0

    for source in evidence:
        evaluation = source["evaluation"]

        if evaluation["relevance"] != "high":
            continue

        if evaluation["authority"] not in {"high", "medium"}:
            continue

        if evaluation["independence"] == "derived":
            continue

        if evaluation["stance"] not in {"supports", "contradicts"}:
            continue

        if not evaluation["quote"].strip():
            continue

        domain = extract_domain(source["url"])

        if not domain:
            continue

        eligible_sources += 1

        if evaluation["stance"] == "supports":
            supporting_domains.add(domain)

        if evaluation["stance"] == "contradicts":
            contradicting_domains.add(domain)

    unique_domains = supporting_domains | contradicting_domains

    conflicting_evidence = bool(
        supporting_domains and contradicting_domains
    )

    needs_more_evidence = (
        len(supporting_domains) < 2
        and len(contradicting_domains) < 2
    ) or conflicting_evidence

    return AggregationResult(
        total_sources=len(evidence),
        eligible_sources=eligible_sources,
        unique_domains=len(unique_domains),
        supporting_domains=sorted(supporting_domains),
        contradicting_domains=sorted(contradicting_domains),
        conflicting_evidence=conflicting_evidence,
        needs_more_evidence=needs_more_evidence,
    )