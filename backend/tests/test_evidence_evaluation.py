import asyncio
import os

import pytest

from app.evidence_evaluation import evaluate_evidence


TEST_CASES = [
    (
        "completed_event",
        "The city opened 15 new public libraries in 2024.",
        "During 2024, the municipality opened 15 new public libraries.",
        "supports",
    ),
    (
        "contradictory_number",
        "The city opened 15 new public libraries in 2024.",
        "Only 8 new public libraries opened in 2024.",
        "contradicts",
    ),
    (
        "planned_event",
        "The city opened 15 new public libraries in 2024.",
        "The municipality announced plans to open 15 new public libraries in 2024.",
        "insufficient",
    ),
    (
        "irrelevant_evidence",
        "The city opened 15 new public libraries in 2024.",
        "The municipality purchased 15 new electric buses in 2024.",
        "irrelevant",
    ),
    (
        "prediction",
        "The company's revenue increased by 20% in 2025.",
        "Analysts predicted a 20% increase in revenue for 2025.",
        "insufficient",
    ),
    (
        "application_vs_approval",
        "The university received research funding.",
        "The university submitted an application for research funding.",
        "insufficient",
    ),
    (
        "correlation_vs_causation",
        "Drinking coffee causes higher productivity.",
        "Researchers observed a correlation between coffee consumption and productivity.",
        "insufficient",
    ),
    (
        "finnish_support",
        "Yritys palkkasi 50 uutta työntekijää.",
        "Yritys palkkasi yhteensä 50 uutta työntekijää.",
        "supports",
    ),
    (
        "finnish_contradiction",
        "Koulu avattiin vuonna 2019.",
        "Koulu avattiin ensimmäisen kerran vuonna 2022.",
        "contradicts",
    ),
    (
        "finnish_intention",
        "Kaupunki rakensi uuden sairaalan.",
        "Kaupunki suunnittelee uuden sairaalan rakentamista.",
        "insufficient",
    ),
]


@pytest.mark.skipif(
    os.getenv("RUN_LIVE_TESTS") != "1",
    reason="Live AI tests require explicit activation",
)
@pytest.mark.parametrize(
    "name,claim,content,expected",
    TEST_CASES,
    ids=[case[0] for case in TEST_CASES],
)
def test_evidence_stance(name, claim, content, expected):
    source = {
        "title": "Synthetic evaluation source",
        "url": "https://example.org/test",
        "content": content,
    }

    result = asyncio.run(evaluate_evidence(claim, source))

    assert result.stance == expected, (
        f"Expected: {expected}\n"
        f"Received: {result.stance}\n"
        f"Reasoning: {result.reasoning}"
    )