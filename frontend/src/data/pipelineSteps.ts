import type { PipelineStepMeta } from '@/types/analysis'

export const PIPELINE_STEPS: PipelineStepMeta[] = [
  {
    id: 'sector_input',
    title: 'Sector input',
    shortLabel: 'Input',
    description: 'Capture sector focus and optional analyst notes.',
  },
  {
    id: 'company_discovery',
    title: 'Company discovery',
    shortLabel: 'Discovery',
    description: 'Identify liquid public names relevant to the sector.',
  },
  {
    id: 'stock_analysis',
    title: 'Stock analysis',
    shortLabel: 'Prices',
    description: 'Pull price series and compute movement vs benchmarks.',
  },
  {
    id: 'event_detection',
    title: 'Event detection',
    shortLabel: 'Events',
    description: 'Flag statistically significant volatility windows.',
  },
  {
    id: 'web_search',
    title: 'Web search',
    shortLabel: 'Search',
    description: 'Retrieve news and filings that may explain moves.',
  },
  {
    id: 'event_ranking',
    title: 'Event ranking',
    shortLabel: 'Rank',
    description: 'Score and order explanations by relevance.',
  },
]
