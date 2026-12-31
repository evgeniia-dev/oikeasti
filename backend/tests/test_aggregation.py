from app.aggregation import aggregate_evidence


def create_source(
    url,
    stance="supports",
    authority="high",
    relevance="high",
    independence="original",
    quote="Relevant evidence.",
):
    return {
        "url": url,
        "evaluation": {
            "stance": stance,
            "authority": authority,
            "relevance": relevance,
            "independence": independence,
            "quote": quote,
        },
    }


def test_single_source():
    evidence = [
        create_source("https://example.org/article"),
    ]

    result = aggregate_evidence(evidence)

    assert result.needs_more_evidence is True
    assert result.unique_domains == 1


def test_two_supporting_domains():
    evidence = [
        create_source("https://example.org/article"),
        create_source("https://example.com/report"),
    ]

    result = aggregate_evidence(evidence)

    assert result.needs_more_evidence is False
    assert result.unique_domains == 2


def test_two_contradicting_domains():
    evidence = [
        create_source("https://example.org/article", "contradicts"),
        create_source("https://example.com/report", "contradicts"),
    ]

    result = aggregate_evidence(evidence)

    assert result.needs_more_evidence is False
    assert len(result.contradicting_domains) == 2


def test_duplicate_domains():
    evidence = [
        create_source("https://example.org/article1"),
        create_source("https://example.org/article2"),
        create_source("https://www.example.org/article3"),
    ]

    result = aggregate_evidence(evidence)

    assert result.unique_domains == 1
    assert result.needs_more_evidence is True


def test_conflicting_evidence():
    evidence = [
        create_source("https://example.org/article", "supports"),
        create_source("https://example.com/report", "contradicts"),
    ]

    result = aggregate_evidence(evidence)

    assert result.conflicting_evidence is True
    assert result.needs_more_evidence is True


def test_low_authority():
    evidence = [
        create_source("https://example.org", authority="low"),
        create_source("https://example.com", authority="low"),
    ]

    result = aggregate_evidence(evidence)

    assert result.eligible_sources == 0
    assert result.needs_more_evidence is True


def test_derived_sources():
    evidence = [
        create_source("https://example.org"),
        create_source("https://example.com", independence="derived"),
    ]

    result = aggregate_evidence(evidence)

    assert result.eligible_sources == 1
    assert result.needs_more_evidence is True


def test_irrelevant_sources():
    evidence = [
        create_source("https://example.org", relevance="low"),
        create_source("https://example.com", relevance="low"),
    ]

    result = aggregate_evidence(evidence)

    assert result.eligible_sources == 0
    assert result.needs_more_evidence is True


def test_missing_quotation():
    evidence = [
        create_source("https://example.org"),
        create_source("https://example.com", quote=""),
    ]

    result = aggregate_evidence(evidence)

    assert result.eligible_sources == 1
    assert result.needs_more_evidence is True


def test_empty_evidence():
    result = aggregate_evidence([])

    assert result.total_sources == 0
    assert result.unique_domains == 0
    assert result.needs_more_evidence is True