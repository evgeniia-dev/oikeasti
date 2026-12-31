import type { ClaimResponse } from './api'
import type { Language } from './translations'
import './Results.css'

interface ResultsProps {
  result: ClaimResponse
  language: Language
  onReset: () => void
}

const content = {
  en: {
    claim: 'Your claim',
    supported: 'Supported',
    contradicted: 'Contradicted',
    conflicting: 'Conflicting evidence',
    insufficient: 'Not enough evidence',
    independence: 'Independence unconfirmed',
    unverifiable: 'Unverifiable',
    sources: 'Sources',
    details: 'View investigation details',
    searches: 'Search queries',
    planning: 'Follow-up investigation',
    relationships: 'Source relationships',
    rejected: 'Rejected assessments',
    reset: 'Check another claim',
    disclaimer:
      'AI can make mistakes. Always check the original sources.',
  },
  fi: {
    claim: 'Väitteesi',
    supported: 'Näyttö tukee väitettä',
    contradicted: 'Näyttö kumoaa väitteen',
    conflicting: 'Ristiriitaista näyttöä',
    insufficient: 'Ei riittävästi näyttöä',
    independence: 'Riippumattomuutta ei voitu vahvistaa',
    unverifiable: 'Ei todennettavissa',
    sources: 'Lähteet',
    details: 'Näytä tarkistuksen tiedot',
    searches: 'Hakukyselyt',
    planning: 'Jatkoselvitys',
    relationships: 'Lähteiden väliset suhteet',
    rejected: 'Hylätyt arviot',
    reset: 'Tarkista uusi väite',
    disclaimer:
      'Tekoäly voi tehdä virheitä. Tarkista aina alkuperäiset lähteet.',
  },
}

function Results({ result, language, onReset }: ResultsProps) {
  const t = content[language]

  function getVerdict() {
    if (result.status === 'unverifiable') {
      return { text: t.unverifiable, style: 'neutral' }
    }

    if (result.status === 'conflicting') {
      return { text: t.conflicting, style: 'warning' }
    }

    if (result.status === 'independence_unconfirmed') {
      return { text: t.independence, style: 'warning' }
    }

    if (result.status === 'sufficient') {
      if (result.decision?.stance === 'supports') {
        return { text: t.supported, style: 'supported' }
      }

      if (result.decision?.stance === 'contradicts') {
        return { text: t.contradicted, style: 'contradicted' }
      }
    }

    return { text: t.insufficient, style: 'neutral' }
  }

  const verdict = getVerdict()

  const sources = result.sources
    .map((source, index) => ({
      ...source,
      id: index + 1,
    }))
    .filter(
      (source) =>
        source.evaluation.stance !== 'irrelevant' &&
        source.evaluation.quote.trim() !== '' &&
        /^https?:\/\//i.test(source.url)
    )

  return (
    <main className="results">
      <section className="results-intro">
        <p className="results-label">{t.claim}</p>

        <p className="results-claim">{result.claim}</p>

        <h1
          className={`results-verdict ${verdict.style}`}
        >
          {verdict.text}<span>.</span>
        </h1>

        {result.assessment?.[language]?.trim() && (
          <p
            className="results-assessment"
            lang={language}
          >
            {result.assessment[language]}
          </p>
        )}
      </section>

      {sources.length > 0 && (
        <section className="results-sources">
          <h2>{t.sources}</h2>

          {sources.map((source) => (
            <article
              className="result-source"
              key={source.url}
            >
              <span className="source-number">
                {String(source.id).padStart(2, '0')}
              </span>

              <div className="source-content">
                <a
                  href={source.url}
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  {source.title} ↗
                </a>

                <blockquote>
                  “{source.evaluation.quote}”
                </blockquote>
              </div>
            </article>
          ))}
        </section>
      )}

      <details className="investigation-details">
        <summary>{t.details}</summary>

        {result.searches.length > 0 && (
          <>
            <h3>{t.searches}</h3>

            {result.searches.map((query, index) => (
              <p key={index}>{query}</p>
            ))}
          </>
        )}

        {result.search_plans.length > 0 && (
          <>
            <h3>{t.planning}</h3>

            {result.search_plans.map((plan, index) => (
              <p key={index}>{plan.reasoning}</p>
            ))}
          </>
        )}

        {result.independence.length > 0 && (
          <>
            <h3>{t.relationships}</h3>

            {result.independence.map((pair, index) => (
              <p key={index}>
                {pair.source_a} + {pair.source_b} —{' '}
                {pair.relationship.replaceAll('_', ' ')}
              </p>
            ))}
          </>
        )}

        {result.rejected_sources.length > 0 && (
          <>
            <h3>{t.rejected}</h3>

            {result.rejected_sources.map((source, index) => (
              <p key={index}>
                {source.title} — {source.reason}
              </p>
            ))}
          </>
        )}
      </details>

      <p className="results-disclaimer">
        {t.disclaimer}
      </p>

      <button
        className="results-reset"
        onClick={onReset}
      >
        {t.reset} ↗
      </button>
    </main>
  )
}

export default Results