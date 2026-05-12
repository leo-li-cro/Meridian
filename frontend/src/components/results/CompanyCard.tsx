import { Badge } from '@/components/ui/Badge'
import { Card } from '@/components/ui/Card'
import type { Company } from '@/types/analysis'

interface CompanyCardProps {
  company: Company
}

function formatChange(pct: number): string {
  const sign = pct >= 0 ? '+' : ''
  return `${sign}${pct.toFixed(1)}%`
}

export function CompanyCard({ company }: CompanyCardProps) {
  const positive = company.changePct >= 0
  return (
    <Card className="p-5 transition-transform duration-300 hover:-translate-y-0.5">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-lg font-semibold tracking-tight text-[color:var(--color-fg)]">
              {company.ticker}
            </span>
            <Badge tone="neutral">{company.sector}</Badge>
          </div>
          <p className="mt-1.5 truncate text-sm text-[color:var(--color-muted)]">
            {company.name}
          </p>
        </div>
        <div className="text-right">
          <p
            className={`font-mono text-sm font-semibold tabular-nums ${positive ? 'text-emerald-400' : 'text-red-400'}`}
          >
            {formatChange(company.changePct)}
          </p>
          <p className="mt-0.5 font-mono text-[10px] uppercase tracking-wider text-[color:var(--color-muted)]">
            {company.marketCapLabel}
          </p>
        </div>
      </div>
    </Card>
  )
}
