import { useEffect } from 'react'

export function useParallax() {
  useEffect(() => {
    const page = document.querySelector<HTMLElement>('.page')

    if (!page) return

    const handleMouseMove = (event: MouseEvent) => {
      const x = (event.clientX / window.innerWidth - 0.5) * 40
      const y = (event.clientY / window.innerHeight - 0.5) * 40

      page.style.setProperty('--mouse-x', `${x}px`)
      page.style.setProperty('--mouse-y', `${y}px`)
    }

    const resetPosition = () => {
      page.style.setProperty('--mouse-x', '0px')
      page.style.setProperty('--mouse-y', '0px')
    }

    window.addEventListener('mousemove', handleMouseMove)
    document.documentElement.addEventListener('mouseleave', resetPosition)

    return () => {
      window.removeEventListener('mousemove', handleMouseMove)
      document.documentElement.removeEventListener('mouseleave', resetPosition)
    }
  }, [])
}