/**
 * useSession -- WebSocket hook for managing a live browser session.
 *
 * Connects to the FastAPI backend at /ws/session/{id} and exposes
 * reactive state for session status, activity logs, and live frames.
 */
import { useCallback, useEffect, useRef, useState } from 'react'

/* ------------------------------------------------------------------ */
/*  Types                                                              */
/* ------------------------------------------------------------------ */

export type SessionStatus =
  | 'idle'
  | 'connecting'
  | 'running'
  | 'paused'
  | 'completed'
  | 'error'

export interface LogEntry {
  type: 'log' | 'error' | 'field'
  message: string
  ts: number
}

/** Inbound messages from the server. */
interface ServerMessage {
  type: 'session_created' | 'live_url' | 'session_reconnected' | 'log' | 'field' | 'status' | 'error'
  session_id?: string
  url?: string          // live view URL for 'live_url'
  message?: string     // text for log / error / field
  status?: SessionStatus
}

/* ------------------------------------------------------------------ */
/*  Hook                                                               */
/* ------------------------------------------------------------------ */

export function useSession() {
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [status, setStatus] = useState<SessionStatus>('idle')
  const [logs, setLogs] = useState<LogEntry[]>([])
  const [liveUrl, setLiveUrl] = useState<string | null>(null)

  const wsRef = useRef<WebSocket | null>(null)

  /* ---- helpers --------------------------------------------------- */

  const addLog = useCallback((type: LogEntry['type'], message: string) => {
    setLogs(prev => [...prev, { type, message, ts: Date.now() }])
  }, [])

  /** Derive ws:// or wss:// from the current page protocol. */
  const wsUrl = useCallback((path: string): string => {
    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    return `${proto}//${window.location.host}${path}`
  }, [])

  /* ---- connection management ------------------------------------- */

  const disconnect = useCallback(() => {
    const ws = wsRef.current
    if (ws) {
      ws.close()
      wsRef.current = null
    }
  }, [])

  const connect = useCallback(() => {
    // Tear down any existing connection first.
    disconnect()

    setStatus('connecting')
    setLogs([])
    setLiveUrl(null)
    setSessionId(null)

    const ws = new WebSocket(wsUrl('/ws/session/new'))
    wsRef.current = ws

    ws.onopen = () => {
      addLog('log', 'Connected to server.')
    }

    ws.onmessage = (event: MessageEvent) => {
      let msg: ServerMessage
      try {
        msg = JSON.parse(event.data as string) as ServerMessage
      } catch {
        addLog('error', 'Malformed server message.')
        return
      }

      switch (msg.type) {
        case 'session_created':
          setSessionId(msg.session_id ?? null)
          setStatus('running')
          addLog('log', `Session created: ${msg.session_id ?? 'unknown'}`)
          break

        case 'live_url':
          if (msg.url) setLiveUrl(msg.url)
          break

        case 'log':
          addLog('log', msg.message ?? '')
          break

        case 'field':
          addLog('field', msg.message ?? '')
          break

        case 'status':
          if (msg.status) setStatus(msg.status)
          break

        case 'error':
          addLog('error', msg.message ?? 'Unknown error')
          setStatus('error')
          break
      }
    }

    ws.onerror = () => {
      addLog('error', 'WebSocket error.')
      setStatus('error')
    }

    ws.onclose = () => {
      // Only transition to idle if we were not already in a terminal state.
      setStatus(prev => (prev === 'error' || prev === 'completed') ? prev : 'idle')
    }
  }, [disconnect, wsUrl, addLog])

  /* ---- commands -------------------------------------------------- */

  const send = useCallback((payload: Record<string, unknown>) => {
    const ws = wsRef.current
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(payload))
    }
  }, [])

  const startSession = useCallback(
    (url: string, profileId: number) => {
      send({ type: 'start', url, profile_id: profileId })
    },
    [send],
  )

  const sendCorrection = useCallback(
    (message: string) => {
      send({ type: 'correction', message })
    },
    [send],
  )

  const pause = useCallback(() => {
    send({ type: 'pause' })
  }, [send])

  const resume = useCallback(() => {
    send({ type: 'resume' })
  }, [send])

  /* ---- cleanup on unmount ---------------------------------------- */

  useEffect(() => {
    return () => {
      wsRef.current?.close()
    }
  }, [])

  /* ---- public API ------------------------------------------------ */

  return {
    sessionId,
    status,
    logs,
    liveUrl,
    connect,
    startSession,
    sendCorrection,
    pause,
    resume,
    disconnect,
  } as const
}
