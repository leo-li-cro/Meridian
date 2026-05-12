import { PIPELINE_STEPS } from '@/data/pipelineSteps'
import type { PipelineStepId, StepStatus } from '@/types/analysis'

const GROUP_ORDER: PipelineStepId[] = PIPELINE_STEPS.map((s) => s.id)

/** Map backend `status` string to active column index (0–5). */
const BACKEND_STATUS_TO_ACTIVE_INDEX: Record<string, number> = {
  finding_companies: 1,
  validating_companies: 1,
  companies_discovered: 2,
  fetching_stock_prices: 2,
  assigning_sectors: 2,
  detecting_timeframes: 3,
  filtering_sector_events: 3,
  searching_real_world_events: 4,
  ranking_events: 5,
}

export function backendStatusToActiveIndex(status: string): number | undefined {
  return BACKEND_STATUS_TO_ACTIVE_INDEX[status]
}

export function getIdleStepStatuses(): Record<PipelineStepId, StepStatus> {
  return Object.fromEntries(
    GROUP_ORDER.map((id) => [id, 'pending' as const]),
  ) as Record<PipelineStepId, StepStatus>
}

/** All steps complete (used when `done`). */
export function getCompleteStepStatuses(): Record<PipelineStepId, StepStatus> {
  return Object.fromEntries(
    GROUP_ORDER.map((id) => [id, 'complete' as const]),
  ) as Record<PipelineStepId, StepStatus>
}

/**
 * Derive per-step UI state from backend pipeline status.
 * `activeIndex` is which column (0–5) is currently active.
 */
function buildFromActiveIndex(activeIndex: number): Record<PipelineStepId, StepStatus> {
  return Object.fromEntries(
    GROUP_ORDER.map((id, i) => {
      if (i < activeIndex) return [id, 'complete' as const]
      if (i === activeIndex) return [id, 'active' as const]
      return [id, 'pending' as const]
    }),
  ) as Record<PipelineStepId, StepStatus>
}

export function buildStepStatusesFromBackend(
  status: string,
): Record<PipelineStepId, StepStatus> {
  if (status === 'done') {
    return getCompleteStepStatuses()
  }
  if (status === 'error') {
    return getIdleStepStatuses()
  }
  const active = backendStatusToActiveIndex(status)
  if (active === undefined) {
    return getIdleStepStatuses()
  }
  return buildFromActiveIndex(active)
}

/** Mark the step at `activeIndex` as error; earlier steps complete, later pending. */
export function buildErrorStepStatuses(
  activeIndex: number,
): Record<PipelineStepId, StepStatus> {
  return Object.fromEntries(
    GROUP_ORDER.map((id, i) => {
      if (i < activeIndex) return [id, 'complete' as const]
      if (i === activeIndex) return [id, 'error' as const]
      return [id, 'pending' as const]
    }),
  ) as Record<PipelineStepId, StepStatus>
}
