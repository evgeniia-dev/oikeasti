import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { useParallax } from './useParallax'
import { translations } from './translations'
import type { Language } from './translations'
import { verifyClaim } from './api'
import type { ClaimResponse } from './api'
import HowItWorks from './HowItWorks'
import About from './About'
import Results from './Results'
import './App.css'

function QuestionMark({ className }: { className: string }) {
  return (
    <svg
      className={className}
      viewBox="0 0 600 1000"
      fill="currentColor"
      aria-hidden="true"
    >
      <path d="
        M 0 300
        C 0 115 125 0 300 0
        C 480 0 600 105 600 270
        C 600 405 525 470 420 535
        C 355 575 350 610 350 680
        L 150 680
        C 150 505 185 455 290 385
        C 365 335 395 310 395 260
        C 395 205 355 175 295 175
        C 230 175 195 220 195 300
        Z
      " />
      <circle cx="250" cy="865" r="115" />
    </svg>
  )
}

function App() {
  const [claim, setClaim] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<ClaimResponse | null>(null)

  const [error, setError] = useState<
    'invalid' | 'server' | 'limit' | 'timeout' | null
  >(null)

  const [language, setLanguage] = useState<Language>(() => {
    return localStorage.getItem('language') === 'fi' ? 'fi' : 'en'
  })

  const t = translations[language]

  useParallax()

  useEffect(() => {
    localStorage.setItem('language', language)
    document.documentElement.lang = language
    document.title = t.title
  }, [language, t.title])

  useEffect(() => {
    window.scrollTo(0, 0)
  }, [result, loading])

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (loading) return

    if (claim.trim().length < 3) {
      setError('invalid')
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await verifyClaim(claim, language)
      setResult(response)
    } catch (err) {
      if (err instanceof Error && err.message.includes('429')) {
        setError('limit')
      } else if (
        err instanceof Error &&
        err.message.includes('504')
      ) {
        setError('timeout')
      } else {
        setError('server')
      }
    } finally {
      setLoading(false)
    }
  }

  function handleReset() {
    setClaim('')
    setResult(null)
    setError(null)
  }

  return (
    <div className={`page ${result ? 'results-page' : ''}`}>
      <header className="header">
        <button
          className="logo-button"
          onClick={handleReset}
          disabled={loading}
          aria-label={language === 'en' ? 'Home' : 'Etusivu'}
        >
          <img
            src={`${import.meta.env.BASE_URL}images/logo-apricot.png`}
            alt="Oikeasti"
            className="logo"
          />
        </button>

        <nav className="navigation">
          <HowItWorks language={language} />
          <About language={language} />

          <div className="language-switch">
            <button
              className={language === 'en' ? 'active' : ''}
              onClick={() => setLanguage('en')}
              aria-pressed={language === 'en'}
              aria-label="English"
            >
              EN
            </button>

            <span>/</span>

            <button
              className={language === 'fi' ? 'active' : ''}
              onClick={() => setLanguage('fi')}
              aria-pressed={language === 'fi'}
              aria-label="Suomi"
            >
              FI
            </button>
          </div>
        </nav>
      </header>

      {!result && (
        <div className="decorations" aria-hidden="true">
          <QuestionMark className="question-left" />
          <QuestionMark className="question-right" />
        </div>
      )}

      {loading ? (
        <main className="hero investigation-loading">
          <h1 className="loading-title">
            {language === 'en' ? "Let's see" : 'Katsotaan'}
            <span>.</span>
          </h1>

          <div className="loading-dots" aria-hidden="true">
            <span></span>
            <span></span>
            <span></span>
          </div>

          <p className="loading-message" role="status">
            {language === 'en'
              ? 'Investigating your claim...'
              : 'Tarkistetaan väitettäsi...'}
          </p>
        </main>
      ) : result ? (
        <Results
          result={result}
          language={language}
          onReset={handleReset}
        />
      ) : (
        <main className="hero">
          <h1 className={language === 'fi' ? 'finnish' : ''}>
            {t.headline}<span>?</span>
          </h1>

          <form
            className="search-container"
            onSubmit={handleSubmit}
          >
            <input
              type="text"
              placeholder={t.placeholder}
              aria-label={t.placeholder}
              value={claim}
              maxLength={1000}
              onChange={(event) => {
                setClaim(event.target.value)
                setError(null)
              }}
            />

            <button
              type="submit"
              className="search-button"
            >
              {t.checkClaim} ↗
            </button>
          </form>

          <button
            className="example-button"
            onClick={() => {
              setClaim(t.example)
              setError(null)
            }}
          >
            {t.tryExample}
          </button>

          <div className="api-feedback" role="alert">
            {error === 'invalid' && (
              <p>
                {language === 'en'
                  ? 'Please enter at least 3 characters.'
                  : 'Kirjoita vähintään 3 merkkiä.'}
              </p>
            )}

            {error === 'server' && (
              <p>
                {language === 'en'
                  ? 'Something went wrong. Please try again.'
                  : 'Jokin meni pieleen. Yritä uudelleen.'}
              </p>
            )}

            {error === 'limit' && (
              <p>
                {language === 'en'
                  ? 'Usage limit reached. Please try again later.'
                  : 'Käyttöraja saavutettu. Yritä myöhemmin uudelleen.'}
              </p>
            )}

            {error === 'timeout' && (
              <p>
                {language === 'en'
                  ? 'The investigation timed out. Please try again.'
                  : 'Tarkistus aikakatkaistiin. Yritä uudelleen.'}
              </p>
            )}
          </div>
        </main>
      )}

      <footer className="footer">
        <img
          src={`${import.meta.env.BASE_URL}images/monogram.png`}
          alt="Oikeasti"
          className="monogram"
        />
      </footer>
    </div>
  )
}

export default App