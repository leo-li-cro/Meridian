import { useCallback, useEffect, useRef, useState } from 'react'
import { AnalysisForm } from '@/components/input/AnalysisForm'
import { AppFooter } from '@/components/layout/AppFooter'
import { AppHeader } from '@/components/layout/AppHeader'
import { PipelineTracker } from '@/components/pipeline/PipelineTracker'
import { HeroSection } from '@/components/sections/HeroSection'
import { DiscoveredCompanies } from '@/components/results/DiscoveredCompanies'
import { ResultsSection } from '@/components/sections/ResultsSection'
import { API_BASE, wsUrlForJob } from '@/lib/apiConfig'
import {
  type ApiCompanyRow,
  type DoneResultPayload,
  mapApiCompanyRows,
  mapDoneResultToSnapshot,
} from '@/lib/mapApiResult'
import {
  backendStatusToActiveIndex,
  buildErrorStepStatuses,
  buildStepStatusesFromBackend,
  getCompleteStepStatuses,
  getIdleStepStatuses,
} from '@/lib/pipelineStatus'
import type { AnalysisSnapshot, Company, StepStatus } from '@/types/analysis'

function App() {
  const [sector, setSector] = useState('')
  const [notes, setNotes] = useState('')
  const [isAnalyzing, setIsAnalyzing] = useState(false)
  const [snapshot, setSnapshot] = useState<AnalysisSnapshot | null>(null)
  const [stepStatus, setStepStatus] = useState<Record<string, StepStatus>>(
    () => getIdleStepStatuses(),
  )
  const [runError, setRunError] = useState<string | null>(null)
  /** Source URLs from the last successful run — used to make loading skeleton rows open tabs (same layout as results). */
  const [priorRankedUrls, setPriorRankedUrls] = useState<string[]>([])
  const [discoveredCompanies, setDiscoveredCompanies] = useState<
    Company[] | null
  >(null)

  const wsRef = useRef<WebSocket | null>(null)
  const lastActiveGroupRef = useRef(1)

  useEffect(() => {
    return () => {
      wsRef.current?.close()
    }
  }, [])

  const handleRun = useCallback(async () => {
    const s = sector.trim()
    if (!s) return

    wsRef.current?.close()
    setRunError(null)
    setSnapshot(null)
    setDiscoveredCompanies(null)
    setIsAnalyzing(true)
    lastActiveGroupRef.current = 1
    setStepStatus(buildStepStatusesFromBackend('finding_companies'))

    try {
      const res = await fetch(`${API_BASE}/run-analysis`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          sector: s,
          notes: notes.trim() || undefined,
        }),
      })
      if (!res.ok) {
        const t = await res.text()
        throw new Error(t || `Request failed (${res.status})`)
      }
      const data = (await res.json()) as { job_id: string }
      const jobId = data.job_id

      const ws = new WebSocket(wsUrlForJob(jobId))
      wsRef.current = ws

      ws.onmessage = (evt) => {
        try {
          const msg = JSON.parse(evt.data as string) as {
            status: string
            message?: string
            result?: DoneResultPayload
            companies?: ApiCompanyRow[]
          }

          if (msg.status === 'error') {
            setStepStatus(buildErrorStepStatuses(lastActiveGroupRef.current))
            setRunError(msg.message ?? 'Pipeline error')
            setIsAnalyzing(false)
            ws.close()
            return
          }

          if (msg.status === 'done' && msg.result) {
            const next = mapDoneResultToSnapshot(msg.result)
            setSnapshot(next)
            setPriorRankedUrls(
              next.rankedEvents
                .map((e) => e.url)
                .filter((u): u is string => Boolean(u?.trim())),
            )
            setStepStatus(getCompleteStepStatuses())
            setIsAnalyzing(false)
            ws.close()
            return
          }

          if (
            msg.status === 'companies_discovered' &&
            Array.isArray(msg.companies)
          ) {
            setDiscoveredCompanies(mapApiCompanyRows(msg.companies))
          }

          const idx = backendStatusToActiveIndex(msg.status)
          if (idx !== undefined) {
            lastActiveGroupRef.current = idx
          }
          setStepStatus(buildStepStatusesFromBackend(msg.status))
        } catch {
          setRunError('Invalid message from server')
        }
      }

      ws.onerror = () => {
        setRunError('WebSocket connection failed')
        setIsAnalyzing(false)
        setStepStatus(getIdleStepStatuses())
      }

      ws.onclose = (ev) => {
        if (ev.code === 1008) {
          setRunError('Unknown or expired job')
          setIsAnalyzing(false)
        }
      }
    } catch (e) {
      setRunError(e instanceof Error ? e.message : String(e))
      setIsAnalyzing(false)
      setStepStatus(getIdleStepStatuses())
    }
  }, [sector, notes])

  return (
    <div className="app-backdrop min-h-dvh">
      <AppHeader />
      <HeroSection />

      <main className="mx-auto max-w-7xl space-y-16 px-4 py-12 sm:px-6 lg:px-8">
        <div id="analysis" className="scroll-mt-24 space-y-10">
          <AnalysisForm
            sector={sector}
            notes={notes}
            onSectorChange={setSector}
            onNotesChange={setNotes}
            onSubmit={handleRun}
            isAnalyzing={isAnalyzing}
            errorMessage={runError}
          />
          <PipelineTracker stepStatus={stepStatus} />
        </div>

        <DiscoveredCompanies companies={discoveredCompanies} />

        <div id="results" className="scroll-mt-24">
          <ResultsSection
            snapshot={snapshot}
            isLoading={isAnalyzing}
            sectorLabel={sector.trim() || 'Your sector'}
            rankedSkeletonUrls={isAnalyzing ? priorRankedUrls : undefined}
          />
        </div>
      </main>

      <AppFooter />
    </div>
  )
}

export default App
