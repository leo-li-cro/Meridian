/** Backend base URL (FastAPI). Override with VITE_API_URL in .env */
export const API_BASE =
  (import.meta.env.VITE_API_URL as string | undefined)?.replace(/\/$/, '') ??
  'http://localhost:8000'

export function wsUrlForJob(jobId: string): string {
  const wsBase = API_BASE.replace(/^http/, 'ws')
  return `${wsBase}/ws/${jobId}`
}
