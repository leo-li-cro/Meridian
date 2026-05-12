/**
 * Domain types for sector analysis UI.
 * Future: import generated types from OpenAPI / backend schema, or map API JSON here.
 */

export type PipelineStepId =
  | 'sector_input'
  | 'company_discovery'
  | 'stock_analysis'
  | 'event_detection'
  | 'web_search'
  | 'event_ranking'

export type StepStatus = 'pending' | 'active' | 'complete' | 'error'

/** Selected company from discovery — maps to backend company list + validation. */
export interface Company {
  id: string
  ticker: string
  name: string
  /** One-sentence main business (from discovery); optional on legacy payloads */
  coreBusiness?: string
  sector: string
  marketCapLabel: string
  /** Mock % move over analysis window */
  changePct: number
}

/** Ranked real-world explanation — maps to EventSummary / ranking agent output. */
export interface RankedRealWorldEvent {
  id: string
  rank: number
  title: string
  summary: string
  /** Primary source URL from the pipeline (opens in new tab) */
  url?: string
  relevanceScore: number
  sourcesCount: number
  /** ISO date of the likely catalyst */
  eventDate?: string
  tags: string[]
}

/** Full analysis payload — future: GET /analysis/:id or WebSocket stream. */
export interface AnalysisSnapshot {
  sector: string
  notes?: string
  companies: Company[]
  rankedEvents: RankedRealWorldEvent[]
}

export interface PipelineStepMeta {
  id: PipelineStepId
  title: string
  shortLabel: string
  description: string
}
