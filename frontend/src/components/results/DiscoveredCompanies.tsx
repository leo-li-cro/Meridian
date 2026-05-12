import type { Company } from '@/types/analysis'

interface DiscoveredCompaniesProps {
  companies: Company[] | null
}

/**
 * Shown as soon as the backend finishes discovery + ticker validation (WebSocket
 * `companies_discovered`), below the pipeline tracker.
 */
export function DiscoveredCompanies({ companies }: DiscoveredCompaniesProps) {
  if (!companies?.length) {
    return null
  }

  return (
    <section className="scroll-mt-20 space-y-5" aria-label="Discovered companies">
      <div className="flex flex-col gap-1 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h2 className="font-[family-name:var(--font-display)] text-lg font-semibold tracking-tight text-[color:var(--color-fg)]">
            Discovered companies
          </h2>
          <p className="mt-0.5 text-sm text-[color:var(--color-muted)]">
            Validated tickers from this run — next steps use price data for these names.
          </p>
        </div>
        <span className="font-mono text-xs text-[color:var(--color-muted)]">
          {companies.length} {companies.length === 1 ? 'name' : 'names'}
        </span>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {companies.map((c, index) => (
          <div
            key={c.id}
            className="group relative overflow-hidden rounded-2xl border border-[color:var(--color-border)] bg-[color:var(--color-surface)] p-5 opacity-0 shadow-[var(--shadow-card)] transition duration-300 before:pointer-events-none before:absolute before:inset-y-0 before:left-0 before:w-[3px] before:bg-gradient-to-b before:from-[color:var(--color-accent)] before:to-teal-600/50 before:opacity-90 animate-[slide-up_0.55s_ease-out_forwards] hover:border-[color:var(--color-accent)]/30 hover:shadow-[0_16px_48px_-20px_rgba(45,212,191,0.22)]"
            style={{ animationDelay: `${index * 0.04}s` }}
          >
            <div className="pointer-events-none absolute -right-10 -top-10 h-28 w-28 rounded-full bg-[color:var(--color-accent)]/[0.06] blur-2xl transition duration-500 group-hover:bg-[color:var(--color-accent)]/[0.1]" />
            <div className="relative">
              <p className="font-mono text-xl font-semibold tracking-tight text-[color:var(--color-fg)]">
                {c.ticker}
              </p>
              <p className="mt-2 line-clamp-2 text-sm font-medium leading-snug text-[color:var(--color-fg)]">
                {c.name}
              </p>
              {c.coreBusiness ? (
                <p className="mt-2 text-xs leading-relaxed text-[color:var(--color-muted)]">
                  {c.coreBusiness}
                </p>
              ) : null}
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}
