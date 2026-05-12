export function HeroSection() {
  return (
    <section
      id="dashboard"
      className="relative border-b border-[color:var(--color-border)] px-4 py-16 sm:px-6 sm:py-20 lg:px-8"
    >
      <div className="pointer-events-none absolute inset-0 bg-gradient-to-b from-[color:var(--color-accent)]/[0.06] to-transparent" />
      <div className="relative mx-auto max-w-7xl">
        <p className="font-mono text-xs uppercase tracking-[0.2em] text-[color:var(--color-accent)]">
          Sector intelligence
        </p>
        <h1 className="mt-4 max-w-3xl font-[family-name:var(--font-display)] text-4xl font-semibold leading-[1.1] tracking-tight text-[color:var(--color-fg)] sm:text-5xl lg:text-[3.25rem]">
          Explain price moves with{' '}
          <span className="bg-gradient-to-r from-[color:var(--color-accent)] to-teal-200/90 bg-clip-text text-transparent">
            ranked real-world events
          </span>
        </h1>
        <p className="mt-5 max-w-2xl text-lg leading-relaxed text-[color:var(--color-muted)]">
          Map a business sector to public companies, scan price behavior, detect
          significant windows, and surface news and catalysts that best explain the tape
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <a
            href="#analysis"
            className="inline-flex items-center justify-center rounded-xl bg-[color:var(--color-accent)] px-5 py-2.5 text-sm font-semibold text-[#04120f] shadow-lg shadow-teal-500/20 transition hover:brightness-110"
          >
            Start an analysis
          </a>
          <a
            href="#pipeline"
            className="inline-flex items-center justify-center rounded-xl border border-[color:var(--color-border-strong)] bg-[color:var(--color-surface)] px-5 py-2.5 text-sm font-medium text-[color:var(--color-fg)] transition hover:bg-white/5"
          >
            View pipeline
          </a>
        </div>
      </div>
    </section>
  )
}
