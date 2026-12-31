import type { Language } from './translations'

const API_URL =
  import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

export type InvestigationStatus =
  | 'sufficient'
  | 'insufficient'
  | 'conflicting'
  | 'independence_unconfirmed'
  | 'unverifiable'

export type EvidenceStance =
  | 'supports'
  | 'contradicts'
  | 'insufficient'
  | 'irrelevant'

export interface ClaimAnalysis {
  claim: string
  interpreted_claim: string
  subject: string
  event: string
  context: string
  temporal_category: 'breaking' | 'current' | 'historical' | 'timeless'
  requires_recent_evidence: boolean
  verifiable: boolean
  entities: string[]
  dates: string[]
  search_queries: string[]
}

export interface EvidenceEvaluation {
  relevance: 'high' | 'medium' | 'low'
  authority: 'high' | 'medium' | 'low' | 'unknown'
  independence: 'original' | 'derived' | 'unknown'
  quote: string
  reasoning: string
  stance: EvidenceStance
}

export interface Source {
  title: string
  url: string
  published_date: string | null
  freshness: string | null
  evaluation: EvidenceEvaluation
}

export interface SourceRelationship {
  source_a: number
  source_b: number
  relationship:
    | 'independent'
    | 'shared_origin'
    | 'duplicate'
    | 'unknown'
  reasoning: string
}

export interface InvestigationDecision {
  decision: Exclude<InvestigationStatus, 'unverifiable'>
  stance: 'supports' | 'contradicts' | null
  needs_more_evidence: boolean
  independent_pairs: [number, number][]
  reasoning: string
}

export interface SearchPlan {
  evidence_gap: string
  search_query: string
  reasoning: string
}

export interface RejectedSource {
  title: string
  url: string
  reason: string
}

export interface ClaimResponse {
  claim: string
  language: Language
  status: InvestigationStatus
  analysis: ClaimAnalysis
  decision: InvestigationDecision | null
  assessment: Record<Language, string> | null
  sources: Source[]
  independence: SourceRelationship[]
  searches: string[]
  search_plans: SearchPlan[]
  rejected_sources: RejectedSource[]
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