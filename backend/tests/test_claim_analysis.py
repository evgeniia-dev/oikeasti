import json

import pytest

from pydantic import ValidationError

from app.claim_analysis import ClaimAnalysis


def make_analysis(dates):
    return {
        "claim": "Finland joined the EU in 2005.",
        "interpreted_claim": "Finland joined the EU in 2005.",
        "subject": "Finland",
        "event": "EU accession",
        "context": "European integration",
        "verifiable": True,
        "entities": ["Finland", "European Union"],
        "dates": dates,
        "temporal_category": "historical",
        "requires_recent_evidence": False,
        "search_queries": ["When did Finland join the EU?"],
    }


@pytest.mark.parametrize(
    "dates, expected",
    [
        ([2005], ["2005"]),
        (["2005"], ["2005"]),
        ([1995, 2005], ["1995", "2005"]),
        ([1995, "2005"], ["1995", "2005"]),
        (["4 April 2023"], ["4 April 2023"]),
        ([" 2005 "], ["2005"]),
        ([], []),
    ],
)
def test_date_normalisation(dates, expected):
    analysis = ClaimAnalysis.model_validate(
        make_analysis(dates)
    )

    assert analysis.dates == expected


@pytest.mark.parametrize(
    "dates",
    [
        [True],
        [2005.5],
        [None],
        [{}],
        [0],
        [10000],
        [""],
        ["   "],
        None,
        "2005",
    ],
)
def test_invalid_dates(dates):
    with pytest.raises(ValidationError):
        ClaimAnalysis.model_validate(
            make_analysis(dates)
        )


def test_integer_year_in_json_response():
    response = json.dumps(make_analysis([2005]))

    analysis = ClaimAnalysis.model_validate_json(response)

    assert analysis.dates == ["2005"]