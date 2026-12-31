import json

from app.claim_analysis import analyse_claim
from app.search import search_evidence
from app.source_filter import filter_sources
from app.evidence_evaluation import (
    evaluate_evidence,
    InvalidQuotationError,
)
from app.independence import (
    assess_independence,
    IndependenceAssessment,
)
from app.aggregation import aggregate_evidence, extract_domain
from app.decision import make_decision
from app.search_planner import plan_follow_up


MAX_SEARCHES = 2
MAX_SOURCES_PER_SEARCH = 2
MAX_TOTAL_SOURCES = 4
MAX_EVALUATION_ATTEMPTS = 6


def prioritise_sources(
    sources: list[dict],
    evidence: list[dict],
) -> list[dict]:

    existing_domains = {
        extract_domain(source["url"])
        for source in evidence
    }

    preferred = []
    remaining = []

    for source in sorted(
        sources,
        key=lambda item: item.get("score", 0) or 0,
        reverse=True,
    ):
        domain = extract_domain(source["url"])

        if domain and domain not in existing_domains:
            preferred.append(source)
            existing_domains.add(domain)
        else:
            remaining.append(source)

    return preferred + remaining


async def investigate_claim(claim: str) -> dict:
    analysis = await analyse_claim(claim)

    if not analysis.verifiable:
        return {
            "analysis": analysis.model_dump(),
            "evidence": [],
            "rejected_sources": [],
            "searches": [],
            "search_plans": [],
            "independence": [],
            "decision": None,
            "status": "unverifiable",
        }

    investigation_objective = json.dumps(
        {
            "original_claim": analysis.claim,
            "interpreted_claim": analysis.interpreted_claim,
            "subject": analysis.subject,
            "event": analysis.event,
            "context": analysis.context,
            "temporal_category": analysis.temporal_category,
        },
        ensure_ascii=False,
    )

    evidence = []
    rejected_sources = []
    seen_urls = set()
    searches = []
    search_plans = []
    evaluation_attempts = 0

    assessment = IndependenceAssessment(relationships=[])

    queries = [
        query.strip()
        for query in analysis.search_queries
        if query.strip()
    ]

    query = (
        queries[0]
        if queries
        else analysis.interpreted_claim
    )

    while len(searches) < MAX_SEARCHES:

        if len(evidence) >= MAX_TOTAL_SOURCES:
            break

        if evaluation_attempts >= MAX_EVALUATION_ATTEMPTS:
            break

        if query.casefold() in {
            previous.casefold() for previous in searches
        }:
            break

        results = await search_evidence(
            query=query,
            temporal_category=analysis.temporal_category,
        )

        searches.append(query)

        accepted, rejected = filter_sources(
            results,
            analysis.temporal_category,
        )

        rejected_sources.extend(rejected)

        candidates = prioritise_sources(
            [
                source for source in accepted
                if source["url"] not in seen_urls
            ],
            evidence,
        )

        added_sources = 0

        for source in candidates:

            if added_sources >= MAX_SOURCES_PER_SEARCH:
                break

            if len(evidence) >= MAX_TOTAL_SOURCES:
                break

            if evaluation_attempts >= MAX_EVALUATION_ATTEMPTS:
                break

            seen_urls.add(source["url"])
            evaluation_attempts += 1

            try:
                evaluation = await evaluate_evidence(
                    investigation_objective,
                    source,
                )

            except InvalidQuotationError as error:
                rejected_sources.append({
                    "title": source["title"],
                    "url": source["url"],
                    "reason": str(error),
                })
                continue

            if evaluation.stance == "irrelevant":
                rejected_sources.append({
                    "title": source["title"],
                    "url": source["url"],
                    "reason": "Irrelevant evidence",
                })
                continue

            evidence.append({
                **source,
                "query": query,
                "evaluation": evaluation.model_dump(),
            })

            added_sources += 1

        aggregation = aggregate_evidence(evidence)

        if not aggregation.needs_more_evidence:
            assessment = await assess_independence(
                investigation_objective,
                evidence,
            )

        decision = make_decision(
            evidence,
            assessment,
        )

        if not decision.needs_more_evidence:
            break

        if len(searches) >= MAX_SEARCHES:
            break

        if len(evidence) >= MAX_TOTAL_SOURCES:
            break

        if evaluation_attempts >= MAX_EVALUATION_ATTEMPTS:
            break

        plan = await plan_follow_up(
            analysis=analysis,
            searches=searches,
            evidence=evidence,
            decision=decision.model_dump(),
        )

        search_plans.append(plan.model_dump())

        query = plan.search_query.strip()

        if not query:
            break

    decision = make_decision(
        evidence,
        assessment,
    )

    return {
        "analysis": analysis.model_dump(),
        "evidence": evidence,
        "rejected_sources": rejected_sources,
        "searches": searches,
        "search_plans": search_plans,
        "independence": assessment.model_dump()["relationships"],
        "decision": decision.model_dump(),
        "status": decision.decision,
    }