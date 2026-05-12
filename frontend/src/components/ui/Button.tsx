import type { ButtonHTMLAttributes, ReactNode } from 'react'
import { cn } from '@/lib/cn'

type ButtonVariant = 'primary' | 'secondary' | 'ghost'

const variantClass: Record<ButtonVariant, string> = {
  primary:
    'bg-[color:var(--color-accent)] text-[#04120f] font-semibold shadow-lg shadow-teal-500/20 hover:brightness-110 active:scale-[0.98]',
  secondary:
    'bg-[color:var(--color-surface-raised)] text-[color:var(--color-fg)] border border-[color:var(--color-border-strong)] hover:bg-white/5',
  ghost: 'text-[color:var(--color-fg-subtle)] hover:text-[color:var(--color-fg)] hover:bg-white/5',
}

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  children: ReactNode
  variant?: ButtonVariant
  className?: string
}

export function Button({
  children,
  variant = 'primary',
  className,
  type = 'button',
  ...rest
}: ButtonProps) {
  return (
    <button
      type={type}
      className={cn(
        'inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm transition-all duration-200 disabled:pointer-events-none disabled:opacity-40',
        variantClass[variant],
        className,
      )}
      {...rest}
    >
      {children}
    </button>
  )
}
