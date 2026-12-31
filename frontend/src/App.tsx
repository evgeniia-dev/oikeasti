import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { useParallax } from './useParallax'
import { translations } from './translations'
import type { Language } from './translations'
import { verifyClaim } from './api'
import HowItWorks from './HowItWorks'
import About from './About'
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
  const [status, setStatus] = useState<
    'idle' | 'received' | 'error' | 'invalid'
  >('idle')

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

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (loading) return

    if (claim.trim().length < 3) {
      setStatus('invalid')
      return
    }

    setLoading(true)
    setStatus('idle')

    try {
      const result = await verifyClaim(claim, language)

      if (result.status === 'received') {
        setStatus('received')
      } else {
        setStatus('error')
      }
    } catch (error) {
      console.error(error)
      setStatus('error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <header className="header">
        <img
          src="/images/logo-apricot.png"
          alt="Oikeasti"
          className="logo"
        />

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

      <div className="decorations" aria-hidden="true">
        <QuestionMark className="question-left" />
        <QuestionMark className="question-right" />
      </div>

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
            disabled={loading}
            onChange={(event) => {
              setClaim(event.target.value)
              setStatus('idle')
            }}
          />

          <button
            type="submit"
            className="search-button"
            disabled={loading}
          >
            {loading
              ? language === 'en'
                ? 'Sending...'
                : 'Lähetetään...'
              : `${t.checkClaim} ↗`}
          </button>
        </form>

        <button
          className="example-button"
          disabled={loading}
          onClick={() => {
            setClaim(t.example)
            setStatus('idle')
          }}
        >
          {t.tryExample}
        </button>

        <div className="api-feedback" role="status">
          {status === 'received' && (
            <p>
              {language === 'en'
                ? 'Claim received successfully.'
                : 'Väite vastaanotettu onnistuneesti.'}
            </p>
          )}

          {status === 'invalid' && (
            <p>
              {language === 'en'
                ? 'Please enter at least 3 characters.'
                : 'Kirjoita vähintään 3 merkkiä.'}
            </p>
          )}

          {status === 'error' && (
            <p>
              {language === 'en'
                ? 'Something went wrong. Please try again.'
                : 'Jokin meni pieleen. Yritä uudelleen.'}
            </p>
          )}
        </div>
      </main>

      <footer className="footer">
        <img
          src="/images/monogram.png"
          alt="Oikeasti"
          className="monogram"
        />
      </footer>
    </div>
  )
}

export default App