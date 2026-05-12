import { RankedEventList } from '@/components/results/RankedEventList'
import { Badge } from '@/components/ui/Badge'
import { Skeleton } from '@/components/ui/Skeleton'
import { cn } from '@/lib/cn'
import type { AnalysisSnapshot } from '@/types/analysis'

interface ResultsSectionProps {
  snapshot: AnalysisSnapshot | null
  isLoading: boolean
  sectorLabel: string
  /** When set (e.g. from a prior completed run), each skeleton row with a URL opens that link in a new tab. */
  rankedSkeletonUrls?: string[]
}

export function ResultsSection({
  snapshot,
  isLoading,
  sectorLabel,
  rankedSkeletonUrls,
}: ResultsSectionProps) {
  return (
    <section className="space-y-12" aria-busy={isLoading}>
      <div className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h2 className="font-[family-name:var(--font-display)] text-2xl font-semibold tracking-tight text-[color:var(--color-fg)]">
            Analysis results
          </h2>
          <p className="mt-1 text-sm text-[color:var(--color-muted)]">
            Top real-world event explanations from the pipeline.
          </p>
        </div>
        <Badge tone="accent">{sectorLabel || 'Sector'}</Badge>
      </div>

      <div>
        <h3 className="mb-4 font-mono text-xs uppercase tracking-widest text-[color:var(--color-muted)]">
          Ranked real-world events
        </h3>
        {isLoading ? (
          <div className="space-y-4">
            {Array.from({ length: 5 }).map((_, i) => {
              const href = rankedSkeletonUrls?.[i]?.trim()
              const inner = (
                <div className="flex gap-4">
                  <Skeleton className="h-12 w-12 shrink-0 rounded-2xl" />
                  <div className="flex-1 space-y-2">
                    <Skeleton className="h-6 w-3/4" />
                    <Skeleton className="h-20 w-full" />
                    <Skeleton className="h-6 w-1/2" />
                  </div>
                </div>
              )
              if (href) {
                return (
                  <a
                    key={i}
                    href={href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={cn(
                      'block rounded-2xl border border-[color:var(--color-border)] bg-[color:var(--color-surface)] p-6',
                      'cursor-pointer outline-none transition duration-300',
                      'hover:border-[color:var(--color-accent)]/45 hover:shadow-[0_12px_40px_-12px_rgba(45,212,191,0.12)]',
                      'focus-visible:ring-2 focus-visible:ring-[color:var(--color-accent)] focus-visible:ring-offset-2 focus-visible:ring-offset-[color:var(--color-bg)]',
                    )}
                    aria-label={`Open previous result source ${i + 1} in a new tab`}
                  >
                    {inner}
                  </a>
                )
              }
              return (
                <div
                  key={i}
                  className="cursor-wait rounded-2xl border border-[color:var(--color-border)] bg-[color:var(--color-surface)] p-6"
                >
                  {inner}
                </div>
              )
            })}
          </div>
        ) : (
          <RankedEventList events={snapshot?.rankedEvents ?? []} />
        )}
      </div>
    </section>
  )
}
