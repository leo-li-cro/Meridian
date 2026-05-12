import { APP_NAME } from '@/data/mockData'

export function AppFooter() {
  return (
    <footer className="mt-24 border-t border-[color:var(--color-border)] bg-[color:var(--color-bg-deep)] py-10">
      <div className="mx-auto flex max-w-7xl flex-col gap-6 px-4 sm:flex-row sm:items-center sm:justify-between sm:px-6 lg:px-8">
        <div>
          <p className="font-[family-name:var(--font-display)] text-sm font-semibold text-[color:var(--color-fg)]">
            {APP_NAME}
          </p>
          <p className="mt-1 max-w-md text-sm text-[color:var(--color-muted)]">
            AI-assisted sector analysis UI — connect your Python pipeline when
            ready. No live market data in this preview.
          </p>
        </div>
        <p className="font-mono text-xs text-[color:var(--color-muted)]">
          © {new Date().getFullYear()} · Static mock · v0.1.0
        </p>
      </div>
    </footer>
  )
}
