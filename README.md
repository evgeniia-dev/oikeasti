# Oikeasti

**A bilingual AI agent for evidence-based fact-checking.**

[Live application](https://evgeniia-dev.github.io/oikeasti/) · [API documentation](https://oikeasti-api.onrender.com/docs)

> [!IMPORTANT]
> **Work in progress.** The live demo is available for testing. Oikeasti can miss relevant sources or misinterpret evidence, especially when a story is still developing. Check the linked sources before relying on a verdict.

### Planned improvements

- Compare the date of the reported event with the article’s publication date so recent articles quoting old statements carry less weight in breaking news checks.
- Improve how the agent distinguishes independent reporting from articles that repeat the same original source.
- Expand regression tests for ambiguous Finnish and English claims, including cases where a follow-up search changes the meaning of the original question.
- Translate investigation details and rejection reasons into Finnish while preserving the original search queries and quotations.

## Oikeasti (Finnish for *really*) checks factual claims in English and Finnish. It searches the web, extracts quotations and assesses whether the sources provide independent evidence for or against a claim.

Each result includes a short explanation in both languages. Readers can inspect the original quotations, open the sources and see which searches the agent ran and why it excluded certain results.

## Example investigation

> Finland joined the European Union in 2005.

**Contradicted.** Finland joined the EU on 1 January 1995.

In this example, the agent searched for *When did Finland join the European Union?* Leaving the disputed year out of the query allowed the search to return other dates.

| Source | Evidence |
| --- | --- |
| [Finnish Government](https://valtioneuvosto.fi/en/finlands-eu-policy/finland-in-the-european-union) | “Finland joined the European Union on 1 January 1995.” |
| [Oxford Reference](https://www.oxfordreference.com/display/10.1093/acref/9780190856427.001.0001/acref-9780190856427-e-1108) | “Finland joined the European Union together with Austria and Sweden at the beginning of 1995.” |

Both sources contradict the year in the claim. Only the first gives the exact date. The agent excluded a third result because it could not locate the proposed quotation in the retrieved text.

## How it works

1. **Interpret the claim.** Identify the subject, event and context, then determine whether the claim is verifiable. The agent skips web searches for subjective opinions.
2. **Retrieve evidence.** Generate search queries and filter results by publication date and page type. Breaking news and current claims require recent evidence. Historical and timeless claims can use older or undated sources.
3. **Evaluate each source.** Assess relevance, authority and the source’s position on the claim. Check that the selected quotation appears in the retrieved text.
4. **Compare sources.** Look for duplicate reporting and shared origins. Several articles quoting the same press release may represent a single source of evidence.
5. **Investigate gaps.** If the evidence is insufficient, the agent can generate a targeted follow-up query using the original interpretation and the evidence already collected.
6. **Return the assessment.** Python rules determine the verdict. A language model explains it in English and Finnish using the selected evidence.

## Verification logic

A conclusive verdict requires at least two eligible sources from different domains that agree and are assessed as independent. The API separates the sufficiency of the evidence from its stance on the claim.

| Decision | Stance | Meaning |
| --- | --- | --- |
| `sufficient` | `supports` | The evidence supports the claim. |
| `sufficient` | `contradicts` | The evidence contradicts the claim. |
| `insufficient` | — | Too few eligible sources establish an answer. |
| `independence_unconfirmed` | — | The sources agree, but independent confirmation is uncertain. |
| `conflicting` | — | Eligible sources disagree. |
| `unverifiable` | — | The statement cannot be assessed as a factual claim. |

## Architecture

The React frontend sends a claim to the FastAPI backend. The backend manages the investigation and returns the verdict, assessment and supporting evidence in a single response.

| Component | Implementation |
| --- | --- |
| Interface | React, TypeScript, Vite · [Results view](frontend/src/Results.tsx) |
| API and orchestration | Python, FastAPI, Pydantic · [API routes](backend/app/main.py) · [Investigation loop](backend/app/investigation.py) |
| Retrieval | [Claim analysis](backend/app/claim_analysis.py) · [Search](backend/app/search.py) · [Source filtering](backend/app/source_filter.py) · [Follow-up planning](backend/app/search_planner.py) |
| Verification | [Evidence evaluation](backend/app/evidence_evaluation.py) · [Source independence](backend/app/independence.py) · [Decision rules](backend/app/decision.py) |
| Explanation | [Bilingual assessment](backend/app/assessment.py) · [LLM client](backend/app/llm.py) |
| Deployment | GitHub Actions and GitHub Pages for the frontend, Render for the API |

## API

```bash
curl -X POST https://oikeasti-api.onrender.com/verify \
  -H 'Content-Type: application/json' \
  -d '{"claim":"Finland joined the European Union in 2005.","language":"en"}'
```

Selected fields from the example response:

```json
{
  "status": "sufficient",
  "decision": {
    "stance": "contradicts",
    "needs_more_evidence": false,
    "independent_pairs": [[1, 2]]
  },
  "assessment": {
    "en": "Finland joined the EU on January 1, 1995, not 2005.",
    "fi": "Suomi liittyi EU:hun 1. tammikuuta 1995, ei 2005."
  }
}
```

The full response also includes the claim analysis, sources, source relationships, searches, follow-up plans and rejected sources.

## Local setup

The commands below use Python 3.11, Node.js 22.20 and npm on macOS or Linux.

```bash
git clone https://github.com/evgeniia-dev/oikeasti.git
cd oikeasti
```

### Backend

For live investigations, configure the search and language model credentials in the backend environment. See the [search client](backend/app/search.py) and [LLM client](backend/app/llm.py) for the configuration names. Keep credentials out of the frontend and version control.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

[Health check](http://127.0.0.1:8000/health) · [Local API documentation](http://127.0.0.1:8000/docs)

### Frontend

Open a second terminal at the repository root.

```bash
cd frontend
npm install
VITE_API_URL=http://127.0.0.1:8000 npm run dev
```

Open [localhost:5173](http://localhost:5173).

## Testing

Run the backend tests from the repository root with the Python virtual environment active.

```bash
cd backend
python -m pytest -v
```

The tests cover claim analysis, evidence aggregation and decisions involving duplicate sources, shared origins, conflicting evidence and missing quotations. Live AI evaluation tests require explicit activation and are skipped by default.

Run the frontend checks from a separate terminal at the repository root.

```bash
cd frontend
npm run lint
npm run build
```

## Limitations

- A quotation can match the source text exactly and still omit important context.
- Source independence is an estimate. Different publishers may rely on the same underlying report.
- A recent article can describe an older event. Check the date of the event as well as the publication date.
- Search results and model evaluations can change between runs. An inconclusive result leaves the claim open.
