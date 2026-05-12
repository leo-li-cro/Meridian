import type { ReactNode } from 'react'
import { cn } from '@/lib/cn'

interface CardProps {
  children: ReactNode
  className?: string
  /** Extra highlight border / glow for primary panels */
  variant?: 'default' | 'accent'
}

export function Card({ children, className, variant = 'default' }: CardProps) {
  return (
    <div
      className={cn(
        'rounded-2xl border border-[color:var(--color-border)] bg-[color:var(--color-surface)] p-6 shadow-[var(--shadow-card)] transition-shadow duration-300',
        variant === 'accent' &&
          'border-[color:var(--color-border-strong)] shadow-[var(--shadow-glow)]',
        className,
      )}
    >
      {children}
    </div>
  )
}
