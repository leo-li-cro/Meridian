import { APP_NAME } from '@/data/mockData'
import { cn } from '@/lib/cn'

const nav = [
  { label: 'Dashboard', href: '#dashboard', active: true },
  { label: 'Analysis', href: '#analysis' },
  { label: 'Methodology', href: '#pipeline' },
]

export function AppHeader() {
  return (
    <header className="sticky top-0 z-50 border-b border-[color:var(--color-border)] bg-[color:var(--color-bg)]/80 backdrop-blur-xl">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between gap-4 px-4 sm:px-6 lg:px-8">
        <a
          href="#"
          className="group flex items-center gap-2.5 transition-opacity hover:opacity-90"
        >
          <span
            className="flex h-9 w-9 items-center justify-center rounded-xl bg-[color:var(--color-accent-dim)] ring-1 ring-[color:var(--color-accent)]/30"
            aria-hidden
          >
            <svg
              className="h-5 w-5 text-[color:var(--color-accent)]"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={1.75}
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M3.75 3v11.25A2.25 2.25 0 006 16.5h2.25M3.75 3h-1.5m1.5 0h16.5m0 0h1.5m-1.5 0v11.25A2.25 2.25 0 0118 16.5h-2.25m-7.5 0h7.5m-7.5 0l-1 3m8.5-3l1 3m0 0l.5 1.5m-.5-1.5h-9.5m0 0l-.5 1.5M9 11.25v1.5M12 9v3.75m3-6v6"
              />
            </svg>
          </span>
          <div className="text-left leading-tight">
            <span className="font-[family-name:var(--font-display)] text-base font-semibold tracking-tight text-[color:var(--color-fg)]">
              {APP_NAME}
            </span>
            <span className="hidden text-xs text-[color:var(--color-muted)] sm:block">
              Financial intelligence
            </span>
          </div>
        </a>

        <nav
          className="hidden items-center gap-1 md:flex"
          aria-label="Primary"
        >
          {nav.map((item) => (
            <a
              key={item.href}
              href={item.href}
              className={cn(
                'rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                item.active
                  ? 'bg-white/5 text-[color:var(--color-fg)]'
                  : 'text-[color:var(--color-muted)] hover:bg-white/5 hover:text-[color:var(--color-fg)]',
              )}
            >
              {item.label}
            </a>
          ))}
        </nav>

        <div className="flex items-center gap-2">
          <span className="hidden rounded-full border border-[color:var(--color-border)] bg-[color:var(--color-surface)] px-3 py-1.5 font-mono text-[10px] uppercase tracking-widest text-[color:var(--color-muted)] sm:inline">
            Preview
          </span>
        </div>
      </div>
    </header>
  )
}
