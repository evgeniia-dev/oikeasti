from app.decision import make_decision
from app.independence import (
    IndependenceAssessment,
    SourceRelationship,
)


def create_source(
    url,
    stance="supports",
    authority="high",
    independence="original",
):
    return {
        "url": url,
        "evaluation": {
            "stance": stance,
            "authority": authority,
            "relevance": "high",
            "independence": independence,
            "quote": "Relevant evidence.",
        },
    }


def create_assessment(relationships):
    return IndependenceAssessment(
        relationships=[
            SourceRelationship(
                source_a=a,
                source_b=b,
                relationship=relationship,
                reasoning="Synthetic test relationship.",
            )
            for a, b, relationship in relationships
        ]
    )


def test_two_independent_supporting_sources():
    evidence = [
        create_source("https://example.org"),
        create_source("https://example.com"),
    ]

    assessment = create_assessment([(1, 2, "independent")])

    result = make_decision(evidence, assessment)

    assert result.decision == "sufficient"
    assert result.stance == "supports"
    assert result.needs_more_evidence is False


def test_two_independent_contradicting_sources():
    evidence = [
        create_source("https://example.org", "contradicts"),
        create_source("https://example.com", "contradicts"),
    ]

    assessment = create_assessment([(1, 2, "independent")])

    result = make_decision(evidence, assessment)

    assert result.decision == "sufficient"
    assert result.stance == "contradicts"
    assert result.needs_more_evidence is False


def test_shared_origin():
    evidence = [
        create_source("https://example.org"),
        create_source("https://example.com"),
    ]

    assessment = create_assessment([(1, 2, "shared_origin")])

    result = make_decision(evidence, assessment)

    assert result.decision == "independence_unconfirmed"
    assert result.needs_more_evidence is True


def test_unknown_independence():
    evidence = [
        create_source("https://example.org"),
        create_source("https://example.com"),
    ]

    assessment = create_assessment([(1, 2, "unknown")])

    result = make_decision(evidence, assessment)

    assert result.decision == "independence_unconfirmed"


def test_duplicate_reporting():
    evidence = [
        create_source("https://example.org"),
        create_source("https://example.com"),
    ]

    assessment = create_assessment([(1, 2, "duplicate")])

    result = make_decision(evidence, assessment)

    assert result.needs_more_evidence is True


def test_conflicting_sources():
    evidence = [
        create_source("https://example.org", "supports"),
        create_source("https://example.com", "contradicts"),
    ]

    assessment = create_assessment([(1, 2, "independent")])

    result = make_decision(evidence, assessment)

    assert result.decision == "conflicting"
    assert result.stance is None


def test_single_authoritative_source():
    evidence = [
        create_source("https://example.org"),
    ]

    assessment = create_assessment([])

    result = make_decision(evidence, assessment)

    assert result.decision == "insufficient"
    assert result.needs_more_evidence is True


def test_low_authority_confirmation():
    evidence = [
        create_source("https://example.org"),
        create_source("https://example.com", authority="low"),
    ]

    assessment = create_assessment([(1, 2, "independent")])

    result = make_decision(evidence, assessment)

    assert result.decision == "insufficient"


def test_syndicated_reporting():
    evidence = [
        create_source("https://example.org"),
        create_source("https://example.com"),
        create_source("https://example.net"),
    ]

    assessment = create_assessment([
        (1, 2, "shared_origin"),
        (1, 3, "shared_origin"),
        (2, 3, "shared_origin"),
    ])

    result = make_decision(evidence, assessment)

    assert result.decision == "independence_unconfirmed"
    assert result.needs_more_evidence is True


def test_independent_confirmation_with_duplicates():
    evidence = [
        create_source("https://example.org"),
        create_source("https://example.com"),
        create_source("https://example.net"),
    ]

    assessment = create_assessment([
        (1, 2, "shared_origin"),
        (1, 3, "independent"),
        (2, 3, "independent"),
    ])

    result = make_decision(evidence, assessment)

    assert result.decision == "sufficient"
    assert result.stance == "supports"
    assert result.needs_more_evidence is False