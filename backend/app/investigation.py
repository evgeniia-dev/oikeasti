from app.claim_analysis import analyse_claim
from app.search import search_evidence


async def investigate_claim(claim: str) -> dict:
    analysis = await analyse_claim(claim)

    if not analysis.verifiable:
        return {
            "analysis": analysis.model_dump(),
            "evidence": [],
            "status": "unverifiable",
        }

    evidence = []
    seen_urls = set()

    for query in analysis.search_queries[:2]:
        results = await search_evidence(query)

        for result in results:
            if result["url"] not in seen_urls:
                seen_urls.add(result["url"])
                evidence.append({
                    **result,
                    "query": query,
                })

    return {
        "analysis": analysis.model_dump(),
        "evidence": evidence,
        "status": "evidence_retrieved" if evidence else "no_evidence",
    }