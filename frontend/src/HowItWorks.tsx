import { useRef } from 'react'
import type { Language } from './translations'
import './HowItWorks.css'

interface HowItWorksProps {
  language: Language
}

const content = {
  en: {
    title: 'How it works',
    introduction:
      'Oikeasti (“Really?” in English) is an AI-powered fact-checking and verification agent built as a personal project and designed to check factual claims and retrieve relevant sources.',
    subtitle:
      'At this point, its functionality is simple and straightforward:',
    steps: [
      {
        title: 'Submit a claim',
        description:
          'Enter a statement you would like to verify, in English or Finnish.',
      },
      {
        title: 'Find the evidence',
        description:
          'Oikeasti searches for relevant sources and gathers information supporting or contradicting the claim.',
      },
      {
        title: 'Compare the findings',
        description:
          'The AI agent examines the evidence, identifies inconsistencies and considers the context.',
      },
      {
        title: 'Explore the results',
        description:
          'Finally, you receive an assessment with an explanation, references and any remaining uncertainties.',
      },
    ],
    disclaimer:
      'But please be aware that AI can make mistakes. Always check the original sources before drawing conclusions. In the end, it is just a personal project to learn and to build.',
    close: 'Close',
  },

  fi: {
    title: 'Miten se toimii?',
    introduction:
      'Oikeasti on henkilökohtaisena projektina kehitetty tekoälypohjainen faktantarkistusagentti, joka on suunniteltu tarkistamaan väitteitä ja etsimään niihin liittyviä lähteitä.',
    subtitle:
      'Tässä vaiheessa sen toiminta on yksinkertaista ja suoraviivaista:',
    steps: [
      {
        title: 'Syötä väite',
        description:
          'Kirjoita väite, jonka haluat tarkistaa, suomeksi tai englanniksi.',
      },
      {
        title: 'Etsi lähteitä',
        description:
          'Oikeasti etsii asiaankuuluvia lähteitä ja kerää tietoa, joka tukee väitettä tai on sen kanssa ristiriidassa.',
      },
      {
        title: 'Vertaile tietoja',
        description:
          'Tekoälyagentti tarkastelee tietoja, tunnistaa ristiriitoja ja ottaa huomioon asiayhteyden.',
      },
      {
        title: 'Tutustu tuloksiin',
        description:
          'Lopuksi saat arvion, joka sisältää perustelut, lähdeviitteet ja mahdolliset epävarmuustekijät.',
      },
    ],
    disclaimer:
      'Muistathan kuitenkin, että tekoäly voi tehdä virheitä. Tarkista aina alkuperäiset lähteet ennen johtopäätösten tekemistä. Loppujen lopuksi tämä on vain henkilökohtainen projekti, jonka tarkoituksena on oppia ja rakentaa.',
    close: 'Sulje',
  },
}

function HowItWorks({ language }: HowItWorksProps) {
  const dialogRef = useRef<HTMLDialogElement>(null)
  const text = content[language]

  return (
    <>
      <button onClick={() => dialogRef.current?.showModal()}>
        {text.title}
      </button>

      <dialog
        ref={dialogRef}
        className="info-modal"
        aria-labelledby="how-title"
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

          <h2 id="how-title">{text.title}</h2>

          <p>{text.introduction}</p>

          <p>{text.subtitle}</p>

          <ol className="steps">
            {text.steps.map((step, index) => (
              <li key={index}>
                <span className="step-number">
                  {String(index + 1).padStart(2, '0')}
                </span>

                <div>
                  <strong>{step.title}: </strong>
                  {step.description}
                </div>
              </li>
            ))}
          </ol>

          <p className="disclaimer">
            {text.disclaimer}
          </p>
        </div>
      </dialog>
    </>
  )
}

export default HowItWorks