import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'

interface AnalysisFormProps {
  sector: string
  notes: string
  onSectorChange: (value: string) => void
  onNotesChange: (value: string) => void
  onSubmit: () => void | Promise<void>
  disabled?: boolean
  isAnalyzing?: boolean
  errorMessage?: string | null
}

/** Sector + notes; submits to FastAPI `/run-analysis` + WebSocket (see App). */
export function AnalysisForm({
  sector,
  notes,
  onSectorChange,
  onNotesChange,
  onSubmit,
  disabled,
  isAnalyzing,
  errorMessage,
}: AnalysisFormProps) {
  return (
    <Card variant="accent" className="opacity-0 animate-[slide-up_0.55s_ease-out_forwards]">
      <div className="flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h2
            id="analysis-heading"
            className="font-[family-name:var(--font-display)] text-xl font-semibold tracking-tight text-[color:var(--color-fg)]"
          >
            New sector run
          </h2>
          <p className="mt-1 text-sm text-[color:var(--color-muted)]">
            Name a sector and add optional context for the agent pipeline.
          </p>
        </div>
      </div>

      <form
        className="mt-6 flex flex-col gap-5"
        onSubmit={(e) => {
          e.preventDefault()
          onSubmit()
        }}
      >
        <div className="grid gap-5 sm:grid-cols-2">
          <div className="sm:col-span-1">
            <label
              htmlFor="sector"
              className="mb-2 block text-xs font-medium uppercase tracking-wider text-[color:var(--color-muted)]"
            >
              Sector
            </label>
            <input
              id="sector"
              name="sector"
              type="text"
              value={sector}
              onChange={(e) => onSectorChange(e.target.value)}
              placeholder="e.g. Semiconductors, Regional Banks"
              className="w-full rounded-xl border border-[color:var(--color-border)] bg-[color:var(--color-bg-deep)] px-4 py-3 text-[color:var(--color-fg)] placeholder:text-[color:var(--color-muted)]/60 outline-none ring-0 transition-[border,box-shadow] focus:border-[color:var(--color-accent)]/50 focus:shadow-[0_0_0_3px_var(--color-accent-dim)]"
              autoComplete="off"
            />
          </div>
          <div className="sm:col-span-1">
            <label
              htmlFor="notes"
              className="mb-2 block text-xs font-medium uppercase tracking-wider text-[color:var(--color-muted)]"
            >
              Notes / query{' '}
              <span className="font-normal normal-case text-[color:var(--color-muted)]/70">
                (optional)
              </span>
            </label>
            <input
              id="notes"
              name="notes"
              type="text"
              value={notes}
              onChange={(e) => onNotesChange(e.target.value)}
              placeholder="Themes, tickers to emphasize, time horizon…"
              className="w-full rounded-xl border border-[color:var(--color-border)] bg-[color:var(--color-bg-deep)] px-4 py-3 text-[color:var(--color-fg)] placeholder:text-[color:var(--color-muted)]/60 outline-none transition-[border,box-shadow] focus:border-[color:var(--color-accent)]/50 focus:shadow-[0_0_0_3px_var(--color-accent-dim)]"
              autoComplete="off"
            />
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <Button
            type="submit"
            disabled={disabled || isAnalyzing || !sector.trim()}
            className="min-w-[160px]"
          >
            {isAnalyzing ? (
              <span className="flex items-center gap-2">
                <span
                  className="h-4 w-4 animate-spin rounded-full border-2 border-[#04120f]/30 border-t-[#04120f]"
                  aria-hidden
                />
                Running…
              </span>
            ) : (
              'Run analysis'
            )}
          </Button>
          {errorMessage ? (
            <p className="text-xs text-red-400" role="alert">
              {errorMessage}
            </p>
          ) : (
            <p className="text-xs text-[color:var(--color-muted)]">
              Runs the live agent pipeline on the backend; progress streams over WebSocket.
            </p>
          )}
        </div>
      </form>
    </Card>
  )
}
