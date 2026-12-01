import { useCallback, useEffect, useState } from 'react'
import { errMsg } from '../utils/formatters'

export function useAsync<T>(fn: () => Promise<T>, deps: unknown[]) {
  const [data, setData] = useState<T | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const run = useCallback(() => {
    setLoading(true)
    setError(null)
    return fn().then(setData).catch((e) => setError(errMsg(e))).finally(() => setLoading(false))
  }, deps)
  useEffect(() => { void run() }, [run])
  return { data, loading, error, reload: run, setData }
}
