import { useCallback, useEffect, useRef, useState } from 'react'
import { coachingService } from '../services/coachingService'
import { apiErrorMessage } from '../services/api'

const POLL_MS = 3000

/**
 * Loads AI coaching feedback for an analysis and (for the owning player) triggers generation once.
 * - GET never calls the LLM; POST is idempotent on the server, so a double call is harmless.
 * - If another request is already generating, we poll until it finishes.
 */
export function useCoaching(analysisId) {
  const [data, setData] = useState(null)        // CoachingResponse from the API
  const [loading, setLoading] = useState(true)  // first GET
  const [busy, setBusy] = useState(false)       // POST in flight
  const [requestError, setRequestError] = useState(null)
  const [forbidden, setForbidden] = useState(false)
  const startedRef = useRef(false)
  const aliveRef = useRef(true)

  const generate = useCallback(async () => {
    startedRef.current = true
    setBusy(true)
    setRequestError(null)
    try {
      const res = await coachingService.generate(analysisId)
      if (aliveRef.current) setData(res)
    } catch (e) {
      if (!aliveRef.current) return
      if (e?.response?.status === 403) setForbidden(true)
      else setRequestError(apiErrorMessage(e, 'Could not reach the server. Please try again.'))
    } finally {
      if (aliveRef.current) setBusy(false)
    }
  }, [analysisId])

  // initial load (+ auto-start for the owner when nothing exists yet)
  useEffect(() => {
    aliveRef.current = true
    startedRef.current = false
    setData(null); setLoading(true); setBusy(false); setRequestError(null); setForbidden(false)

    coachingService.get(analysisId)
      .then((res) => {
        if (!aliveRef.current) return
        setData(res)
        if (res.status === 'NOT_GENERATED' && res.configured && !startedRef.current) generate()
      })
      .catch((e) => aliveRef.current && setRequestError(apiErrorMessage(e, 'Could not load AI feedback.')))
      .finally(() => aliveRef.current && setLoading(false))

    return () => { aliveRef.current = false }
  }, [analysisId, generate])

  // someone (e.g. another tab) is generating: poll until it is done
  useEffect(() => {
    if (busy || data?.status !== 'GENERATING') return undefined
    const timer = setInterval(() => {
      coachingService.get(analysisId)
        .then((res) => {
          if (!aliveRef.current) return
          setData(res)
          if (res.status === 'NOT_GENERATED' && res.configured) generate()   // the other request died
        })
        .catch(() => {})
    }, POLL_MS)
    return () => clearInterval(timer)
  }, [analysisId, busy, data?.status, generate])

  return { data, loading, busy, requestError, forbidden, retry: generate }
}
