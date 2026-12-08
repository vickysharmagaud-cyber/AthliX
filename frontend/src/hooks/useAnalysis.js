import { useEffect, useRef, useState } from 'react'
import { analysisService } from '../services/analysisService'

/** Polls an analysis job's status until COMPLETED/FAILED (section 12). */
export function useAnalysisPolling(analysisJobId, intervalMs = 2500) {
  const [status, setStatus] = useState(null)
  const [error, setError] = useState(null)
  const timerRef = useRef(null)

  useEffect(() => {
    if (!analysisJobId) return
    let cancelled = false

    async function poll() {
      try {
        const data = await analysisService.getStatus(analysisJobId)
        if (cancelled) return
        setStatus(data)
        if (data.status !== 'COMPLETED' && data.status !== 'FAILED') {
          timerRef.current = setTimeout(poll, intervalMs)
        }
      } catch (e) {
        if (!cancelled) setError(e)
      }
    }
    poll()

    return () => {
      cancelled = true
      clearTimeout(timerRef.current)
    }
  }, [analysisJobId, intervalMs])

  return { status, error }
}
