import type { ReactNode } from 'react'
import { cn } from '@/lib/cn'

type BadgeTone = 'neutral' | 'accent' | 'success' | 'warning' | 'violet'

const toneClass: Record<BadgeTone, string> = {
  neutral:
    'bg-white/5 text-[color:var(--color-fg-subtle)] border-white/10',
  accent:
    'bg-[color:var(--color-accent-dim)] text-[color:var(--color-accent)] border-[color:var(--color-accent)]/25',
  success: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
  warning: 'bg-amber-500/10 text-amber-300 border-amber-500/25',
  violet: 'bg-[color:var(--color-violet-dim)] text-violet-300 border-violet-500/25',
}

interface BadgeProps {
  children: ReactNode
  tone?: BadgeTone
  className?: string
}

export function Badge({ children, tone = 'neutral', className }: BadgeProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium tracking-wide',
        toneClass[tone],
        className,
      )}
    >
      {children}
    </span>
  )
}
