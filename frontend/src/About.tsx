import { useRef } from 'react'
import type { Language } from './translations'
import './HowItWorks.css'

interface AboutProps {
  language: Language
}

const content = {
  en: {
    title: 'About Oikeasti',
    button: 'About',
    paragraphs: [
      'Before studying Computer Science, I spent over a decade working in international media, where finding, verifying and occasionally questioning everything was part of my everyday job.',
      'Oikeasti is my attempt to bring my previous career and my current studies together.',
      'I started this project to learn more about AI agents, automated data processing and the possibilities and limitations of using artificial intelligence for fact-checking.',
      'And because I was genuinely curious to see whether I could build one myself.',
    ],
    author: 'Built by Evgeniia Makhalina in Kuopio, Finland.',
    status: 'Under development',
    close: 'Close',
  },

  fi: {
    title: 'Tietoa Oikeastista',
    button: 'Tietoa',
    paragraphs: [
      'Ennen kuin aloitin tietojenkäsittelytieteen opinnot, työskentelin yli kymmenen vuotta kansainvälisessä mediassa, jossa tiedon etsiminen, tarkistaminen ja toisinaan kaiken kyseenalaistaminen olivat osa päivittäistä työtäni.',
      'Oikeasti on yritykseni yhdistää aiempi työurani ja nykyiset opintoni.',
      'Aloitin tämän projektin oppiakseni lisää tekoälyagenteista, automaattisesta tietojenkäsittelystä sekä tekoälyn mahdollisuuksista ja rajoituksista faktantarkistuksessa.',
      'Ja koska olin aidosti utelias näkemään, osaisinko rakentaa sellaisen itse.',
    ],
    author: 'Tekijä: Evgeniia Makhalina, Kuopio, Suomi.',
    status: 'Kehitteillä',
    close: 'Sulje',
  },
}

function About({ language }: AboutProps) {
  const dialogRef = useRef<HTMLDialogElement>(null)
  const text = content[language]

  return (
    <>
      <button onClick={() => dialogRef.current?.showModal()}>
        {text.button}
      </button>

      <dialog
        ref={dialogRef}
        className="info-modal"
        aria-labelledby="about-title"
        onClick={(event) => {
          if (event.target === event.currentTarget) {
            dialogRef.current?.close()
          }
        }}
      >
        <div className="modal-content">
          <button
            className="modal-close"
            aria-label={text.close}
            onClick={() => dialogRef.current?.close()}
          >
            ×
          </button>

          <h2 id="about-title">{text.title}</h2>

          <div className="project-status">
            <span className="status-dot"></span>
            {text.status}
          </div>

          {text.paragraphs.map((paragraph, index) => (
            <p key={index}>{paragraph}</p>
          ))}

          <p>
            <strong>{text.author}</strong>
          </p>

          <div className="social-links">
            <a
              href="https://github.com/evgeniia-dev"
              target="_blank"
              rel="noopener noreferrer"
            >
              GitHub ↗
            </a>

            <a
              href="https://www.linkedin.com/in/hire-evgeniia-makhalina/"
              target="_blank"
              rel="noopener noreferrer"
            >
              LinkedIn ↗
            </a>
          </div>
        </div>
      </dialog>
    </>
  )
}

export default About