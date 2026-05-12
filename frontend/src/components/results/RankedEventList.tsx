import { Badge } from '@/components/ui/Badge'
import { Card } from '@/components/ui/Card'
import { cn } from '@/lib/cn'
import type { RankedRealWorldEvent } from '@/types/analysis'

interface RankedEventListProps {
  events: RankedRealWorldEvent[]
}

function sourceHost(url: string): string {
  try {
    return new URL(url).hostname.replace(/^www\./, '')
  } catch {
    return 'Source'
  }
}

function ExternalLinkIcon({ className }: { className?: string }) {
  return (
    <svg
      className={className}
      width="16"
      height="16"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
      <polyline points="15 3 21 3 21 9" />
      <line x1="10" y1="14" x2="21" y2="3" />
    </svg>
  )
}

interface EventCardBodyProps {
  event: RankedRealWorldEvent
}

function EventCardBody({ event }: EventCardBodyProps) {
  return (
    <>
      <div className="pointer-events-none absolute -right-8 -top-8 h-32 w-32 rounded-full bg-[color:var(--color-violet-dim)] blur-2xl" />
      <div className="relative flex flex-col gap-3 md:flex-row md:items-start md:gap-6">
        <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-[color:var(--color-surface-raised)] font-[family-name:var(--font-display)] text-xl font-bold text-[color:var(--color-accent)] ring-1 ring-white/10">
          {event.rank}
        </div>
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2">
            <h3 className="text-lg font-semibold leading-snug text-[color:var(--color-fg)]">
              {event.title}
            </h3>
            <span className="font-mono text-xs text-[color:var(--color-muted)]">
              {(event.relevanceScore * 100).toFixed(0)}% match
            </span>
          </div>
          <p className="mt-2 text-sm leading-relaxed text-[color:var(--color-muted)]">
            {event.summary}
          </p>
          <div className="mt-4 flex flex-wrap items-center gap-2">
            {event.eventDate && (
              <Badge tone="neutral">{event.eventDate}</Badge>
            )}
            <Badge tone="accent">{event.sourcesCount} sources</Badge>
            {event.tags.map((tag) => (
              <Badge key={tag} tone="violet">
                {tag}
              </Badge>
            ))}
          </div>
          {event.url ? (
            <div className="mt-4">
              <span className="inline-flex max-w-full items-center gap-1.5 rounded-lg border border-[color:var(--color-border)] bg-[color:var(--color-bg-deep)] px-3 py-1.5 font-mono text-xs text-[color:var(--color-accent)] ring-1 ring-[color:var(--color-accent)]/15 transition group-hover:border-[color:var(--color-accent)]/35 group-hover:ring-[color:var(--color-accent)]/25">
                <ExternalLinkIcon className="shrink-0 opacity-90" />
                <span className="truncate">{sourceHost(event.url)}</span>
              </span>
            </div>
          ) : null}
        </div>
      </div>
    </>
  )
}

export function RankedEventList({ events }: RankedEventListProps) {
  return (
    <ol className="flex flex-col gap-4">
      {events.map((event, index) => (
        <li
          key={event.id}
          className="opacity-0 animate-[slide-up_0.55s_ease-out_forwards]"
          style={{ animationDelay: `${index * 0.07}s` }}
        >
          {event.url ? (
            <a
              href={event.url}
              target="_blank"
              rel="noopener noreferrer"
              className={cn(
                'group block rounded-2xl no-underline outline-none',
                'transition duration-300',
                'focus-visible:ring-2 focus-visible:ring-[color:var(--color-accent)] focus-visible:ring-offset-2 focus-visible:ring-offset-[color:var(--color-bg)]',
                'hover:-translate-y-0.5',
              )}
              aria-label={`Open source for: ${event.title}`}
            >
              <Card className="relative overflow-hidden p-5 shadow-[var(--shadow-card)] transition duration-300 group-hover:border-[color:var(--color-accent)]/45 group-hover:shadow-[0_12px_40px_-12px_rgba(45,212,191,0.18)] md:p-6">
                <EventCardBody event={event} />
              </Card>
            </a>
          ) : (
            <Card className="relative overflow-hidden p-5 md:p-6">
              <EventCardBody event={event} />
            </Card>
          )}
        </li>
      ))}
    </ol>
  )
}
