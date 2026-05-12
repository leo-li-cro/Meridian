import { cn } from '@/lib/cn'

interface SkeletonProps {
  className?: string
}

/** Placeholder block — use while async analysis runs. */
export function Skeleton({ className }: SkeletonProps) {
  return <div className={cn('skeleton-shimmer rounded-lg', className)} />
}
