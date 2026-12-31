import type { Language } from './translations'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export interface ClaimResponse {
  claim: string
  language: Language
  status: string
}

export async function verifyClaim(
  claim: string,
  language: Language
): Promise<ClaimResponse> {
  const response = await fetch(`${API_URL}/verify`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      claim: claim.trim(),
      language,
    }),
  })

  if (!response.ok) {
    throw new Error(`API request failed: ${response.status}`)
  }

  return response.json()
}