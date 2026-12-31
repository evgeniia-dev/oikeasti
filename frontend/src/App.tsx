import { useEffect, useState } from 'react'
import { useParallax } from './useParallax'
import { translations } from './translations'
import type { Language } from './translations'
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

        <div className="search-container">
          <input
            type="text"
            placeholder={t.placeholder}
            aria-label={t.placeholder}
            value={claim}
            onChange={(event) => setClaim(event.target.value)}
          />

          <button className="search-button">
            {t.checkClaim} ↗
          </button>
        </div>

        <button
          className="example-button"
          onClick={() => setClaim(t.example)}
        >
          {t.tryExample}
        </button>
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