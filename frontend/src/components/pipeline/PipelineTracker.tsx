import { PIPELINE_STEPS } from '@/data/pipelineSteps'
import { Card } from '@/components/ui/Card'
import type { StepStatus } from '@/types/analysis'

interface PipelineTrackerProps {
  /** Per-step status from job / WebSocket — mock for now */
  stepStatus: Record<string, StepStatus>
}

function StepIcon({ status }: { status: StepStatus }) {
  if (status === 'complete') {
    return (
      <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-500/15 text-emerald-400 ring-1 ring-emerald-500/30">
        <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
        </svg>
      </span>
    )
  }
  if (status === 'active') {
    return (
      <span className="relative flex h-10 w-10 items-center justify-center">
        <span className="absolute inset-0 animate-ping rounded-xl bg-[color:var(--color-accent)]/20" />
        <span className="relative flex h-10 w-10 items-center justify-center rounded-xl bg-[color:var(--color-accent-dim)] text-[color:var(--color-accent)] ring-2 ring-[color:var(--color-accent)]/35">
          <span className="h-2.5 w-2.5 animate-pulse rounded-full bg-[color:var(--color-accent)]" />
        </span>
      </span>
    )
  }
  if (status === 'error') {
    return (
      <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-red-500/15 text-red-400 ring-1 ring-red-500/30">
        <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
        </svg>
      </span>
    )
  }
  return (
    <span className="flex h-10 w-10 items-center justify-center rounded-xl border border-[color:var(--color-border)] bg-[color:var(--color-bg-deep)] text-[color:var(--color-muted)]">
      <span className="h-2 w-2 rounded-full bg-current opacity-35" />
    </span>
  )
}

export function PipelineTracker({ stepStatus }: PipelineTrackerProps) {
  return (
    <section id="pipeline" aria-labelledby="pipeline-heading">
      <div className="mb-6">
        <h2
          id="pipeline-heading"
          className="font-[family-name:var(--font-display)] text-xl font-semibold tracking-tight text-[color:var(--color-fg)]"
        >
          Agent pipeline
        </h2>
        <p className="mt-1 text-sm text-[color:var(--color-muted)]">
          End-to-end stages from sector input to ranked real-world events.
        </p>
      </div>

      <ol className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
        {PIPELINE_STEPS.map((step, index) => {
          const status = stepStatus[step.id] ?? 'pending'
          return (
            <li
              key={step.id}
              className="opacity-0 animate-[slide-up_0.55s_ease-out_forwards]"
              style={{ animationDelay: `${index * 0.05}s` }}
            >
              <Card className="h-full p-4 transition-transform duration-300 hover:-translate-y-0.5">
                <div className="flex items-start justify-between gap-2">
                  <p className="font-mono text-[10px] uppercase tracking-widest text-[color:var(--color-muted)]">
                    {String(index + 1).padStart(2, '0')}
                  </p>
                  <StepIcon status={status} />
                </div>
                <p className="mt-3 font-medium leading-snug text-[color:var(--color-fg)]">
                  {step.title}
                </p>
                <p className="mt-1.5 text-xs leading-relaxed text-[color:var(--color-muted)]">
                  {step.description}
                </p>
              </Card>
            </li>
          )
        })}
      </ol>
    </section>
  )
}
