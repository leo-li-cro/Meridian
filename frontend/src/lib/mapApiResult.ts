import type { AnalysisSnapshot, Company, RankedRealWorldEvent } from '@/types/analysis'

/** Shape of `result` on WebSocket `done` from backend (snake_case JSON). */
export interface DoneResultPayload {
  sector: string
  notes?: string | null
  event_summaries_count?: number
  ranking?: string
  companies?: ApiCompanyRow[]
  ranked_events?: ApiRankedEventRow[]
}

export interface ApiCompanyRow {
  id: string
  ticker: string
  name: string
  core_business?: string | null
  sector: string
  market_cap_label: string
  change_pct: number
}

export function mapApiCompanyRows(rows: ApiCompanyRow[]): Company[] {
  return rows.map((c) => ({
    id: c.id,
    ticker: c.ticker,
    name: c.name,
    coreBusiness: c.core_business?.trim() || undefined,
    sector: c.sector,
    marketCapLabel: c.market_cap_label,
    changePct: c.change_pct,
  }))
}

export interface ApiRankedEventRow {
  id: string
  rank: number
  title: string
  summary: string
  url?: string | null
  relevance_score: number
  sources_count: number
  event_date?: string
  tags: string[]
}

export function mapDoneResultToSnapshot(payload: DoneResultPayload): AnalysisSnapshot {
  const companies = payload.companies
    ? mapApiCompanyRows(payload.companies)
    : []

  const rankedEvents: RankedRealWorldEvent[] =
    payload.ranked_events?.map((e) => ({
      id: e.id,
      rank: e.rank,
      title: e.title,
      summary: e.summary,
      url: e.url ?? undefined,
      relevanceScore: e.relevance_score,
      sourcesCount: e.sources_count,
      eventDate: e.event_date,
      tags: e.tags ?? [],
    })) ?? []

  return {
    sector: payload.sector,
    notes: payload.notes ?? undefined,
    companies,
    rankedEvents,
  }
}
