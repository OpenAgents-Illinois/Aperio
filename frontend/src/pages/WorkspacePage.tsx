/**
 * WorkspacePage -- Split-panel layout for live browser sessions.
 *
 * Left panel:  activity feed, URL input, corrections, status bar.
 * Right panel: live browser canvas streamed over WebSocket.
 */
import { useCallback, useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { useSession } from '../hooks/useSession'
import type { LogEntry, SessionStatus } from '../hooks/useSession'

/* ------------------------------------------------------------------ */
/*  Constants                                                          */
/* ------------------------------------------------------------------ */

const PROFILE_ID = 1 // TODO: replace with profile selector

const ACCENT = '#E8503A'

/* ------------------------------------------------------------------ */
/*  Status indicator config                                            */
/* ------------------------------------------------------------------ */

const STATUS_DOT: Record<SessionStatus, string> = {
  idle:       'bg-slate-400',
  connecting: 'bg-amber-400 animate-pulse',
  running:    'bg-emerald-500 animate-pulse',
  paused:     'bg-amber-500',
  completed:  'bg-blue-500',
  error:      'bg-red-500',
}

const STATUS_LABEL: Record<SessionStatus, string> = {
  idle:       'Idle',
  connecting: 'Connecting...',
  running:    'Running',
  paused:     'Paused',
  completed:  'Completed',
  error:      'Error',
}

/* ------------------------------------------------------------------ */
/*  Log entry styling                                                  */
/* ------------------------------------------------------------------ */

function logClasses(entry: LogEntry): string {
  switch (entry.type) {
    case 'error': return 'text-red-400'
    case 'field': return 'text-indigo-400'
    default:      return 'text-slate-400'
  }
}

function logPrefix(entry: LogEntry): string {
  switch (entry.type) {
    case 'error': return '!'
    case 'field': return '>'
    default:      return '$'
  }
}

/* ================================================================== */
/*  WorkspacePage                                                      */
/* ================================================================== */

export default function WorkspacePage() {
  const {
    sessionId,
    status,
    logs,
    frame,
    connect,
    startSession,
    sendCorrection,
    pause,
    resume,
    disconnect,
  } = useSession()

  /* ---- Local UI state -------------------------------------------- */
  const [url, setUrl] = useState('')
  const [correction, setCorrection] = useState('')

  /* ---- Refs ------------------------------------------------------ */
  const logsEndRef = useRef<HTMLDivElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)

  /* ---- Derived flags --------------------------------------------- */
  const isActive = status === 'running' || status === 'paused' || status === 'connecting'

  /* ---- Auto-scroll logs ------------------------------------------ */
  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

  /* ---- Render frames to canvas ----------------------------------- */
  useEffect(() => {
    if (!frame) return
    const canvas = canvasRef.current
    if (!canvas) return

    const ctx = canvas.getContext('2d')
    if (!ctx) return

    const img = new Image()
    img.onload = () => {
      canvas.width = img.width
      canvas.height = img.height
      ctx.drawImage(img, 0, 0)
    }
    img.src = `data:image/jpeg;base64,${frame}`
  }, [frame])

  /* ---- Cleanup on unmount ---------------------------------------- */
  useEffect(() => {
    return () => {
      disconnect()
    }
  }, [disconnect])

  /* ---- Handlers -------------------------------------------------- */
  const handleGo = useCallback(
    (e: React.FormEvent) => {
      e.preventDefault()
      if (!url.trim()) return
      connect()
      // Small delay to let the WebSocket connect before sending start.
      setTimeout(() => {
        startSession(url.trim(), PROFILE_ID)
      }, 300)
    },
    [url, connect, startSession],
  )

  const handleCorrection = useCallback(
    (e: React.FormEvent) => {
      e.preventDefault()
      if (!correction.trim()) return
      sendCorrection(correction.trim())
      setCorrection('')
    },
    [correction, sendCorrection],
  )

  /* ================================================================ */
  /*  Render                                                           */
  /* ================================================================ */

  return (
    <div
      className="h-screen flex"
      style={{ fontFamily: "'DM Sans', sans-serif" }}
    >
      {/* ---------------------------------------------------------- */}
      {/*  LEFT PANEL                                                 */}
      {/* ---------------------------------------------------------- */}
      <div className="w-[400px] shrink-0 bg-white border-r border-slate-200 flex flex-col">

        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-slate-100">
          <Link to="/" className="flex items-center gap-2">
            <div
              className="w-7 h-7 rounded-lg flex items-center justify-center"
              style={{ background: ACCENT }}
            >
              <span
                className="text-white text-xs font-bold"
                style={{ fontFamily: "'Syne', sans-serif" }}
              >
                A
              </span>
            </div>
            <span
              className="text-lg font-bold text-slate-900"
              style={{ fontFamily: "'Syne', sans-serif" }}
            >
              Aperio
            </span>
          </Link>

          <Link
            to="/settings"
            className="w-8 h-8 rounded-lg flex items-center justify-center text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition-colors"
          >
            <svg
              className="w-[18px] h-[18px]"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={1.5}
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.066 2.573c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.573 1.066c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.066-2.573c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
          </Link>
        </div>

        {/* URL input bar */}
        <form onSubmit={handleGo} className="px-5 py-3 border-b border-slate-100">
          <div className="flex gap-2">
            <input
              type="url"
              value={url}
              onChange={e => setUrl(e.target.value)}
              placeholder="https://greenhouse.io/jobs/..."
              required
              disabled={isActive}
              className="flex-1 bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-400 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            />
            <button
              type="submit"
              disabled={isActive}
              className="px-4 py-2 rounded-lg text-white text-sm font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed hover:opacity-90"
              style={{ background: ACCENT }}
            >
              Go
            </button>
          </div>
        </form>

        {/* Activity feed */}
        <div className="flex-1 overflow-y-auto px-5 py-3 font-mono text-xs leading-relaxed bg-slate-50/50">
          {logs.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="w-10 h-10 rounded-full bg-slate-100 flex items-center justify-center mb-3">
                <svg
                  className="w-5 h-5 text-slate-400"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  strokeWidth={1.5}
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M13.19 8.688a4.5 4.5 0 011.242 7.244l-4.5 4.5a4.5 4.5 0 01-6.364-6.364l1.757-1.757m9.07-9.07a4.5 4.5 0 016.364 6.364l-4.5 4.5a4.5 4.5 0 01-7.244-1.242"
                  />
                </svg>
              </div>
              <p className="text-sm text-slate-500 font-sans">
                Paste a job URL above to start an application
              </p>
            </div>
          ) : (
            <>
              {logs.map((entry, i) => (
                <div key={i} className={`flex items-start gap-2 py-0.5 ${logClasses(entry)}`}>
                  <span className="select-none shrink-0 w-3 text-right opacity-60">
                    {logPrefix(entry)}
                  </span>
                  <span className="break-all">{entry.message}</span>
                </div>
              ))}
              <div ref={logsEndRef} />
            </>
          )}
        </div>

        {/* Correction input */}
        <form
          onSubmit={handleCorrection}
          className="px-5 py-3 border-t border-slate-100"
        >
          <div className="flex gap-2">
            <input
              type="text"
              value={correction}
              onChange={e => setCorrection(e.target.value)}
              placeholder="Send a correction..."
              disabled={!isActive}
              className="flex-1 bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-400 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            />
            <button
              type="submit"
              disabled={!isActive || !correction.trim()}
              className="px-4 py-2 rounded-lg bg-slate-800 text-white text-sm font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed hover:bg-slate-700"
            >
              Send
            </button>
          </div>
        </form>

        {/* Status bar */}
        <div className="flex items-center justify-between px-5 py-3 border-t border-slate-100 bg-white">
          <div className="flex items-center gap-2">
            <span className={`w-2 h-2 rounded-full ${STATUS_DOT[status]}`} />
            <span className="text-xs text-slate-500 font-medium">
              {STATUS_LABEL[status]}
            </span>
          </div>

          {(status === 'running' || status === 'paused') && (
            <button
              onClick={status === 'running' ? pause : resume}
              className="text-xs font-medium px-3 py-1 rounded-md border border-slate-200 text-slate-600 hover:bg-slate-50 transition-colors"
            >
              {status === 'running' ? 'Pause' : 'Resume'}
            </button>
          )}
        </div>
      </div>

      {/* ---------------------------------------------------------- */}
      {/*  RIGHT PANEL                                                */}
      {/* ---------------------------------------------------------- */}
      <div className="flex-1 bg-slate-900 flex flex-col min-w-0">

        {/* Toolbar */}
        <div className="flex items-center gap-4 px-5 py-3 border-b border-slate-800 bg-slate-900">
          <div className="flex items-center gap-2 text-xs text-slate-500 truncate min-w-0">
            {url ? (
              <>
                <svg
                  className="w-3.5 h-3.5 shrink-0 text-slate-600"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  strokeWidth={1.5}
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M12 21a9.004 9.004 0 008.716-6.747M12 21a9.004 9.004 0 01-8.716-6.747M12 21c2.485 0 4.5-4.03 4.5-9S14.485 3 12 3m0 18c-2.485 0-4.5-4.03-4.5-9S9.515 3 12 3m0 0a8.997 8.997 0 017.843 4.582M12 3a8.997 8.997 0 00-7.843 4.582m15.686 0A11.953 11.953 0 0112 10.5c-2.998 0-5.74-1.1-7.843-2.918m15.686 0A8.959 8.959 0 0121 12c0 .778-.099 1.533-.284 2.253m0 0A17.919 17.919 0 0112 16.5c-3.162 0-6.133-.815-8.716-2.247m0 0A9.015 9.015 0 013 12c0-1.605.42-3.113 1.157-4.418"
                  />
                </svg>
                <span className="truncate">{url}</span>
              </>
            ) : (
              <span className="text-slate-600">No URL</span>
            )}
          </div>
          {sessionId && (
            <span className="text-[10px] font-mono text-slate-600 bg-slate-800 px-2 py-0.5 rounded shrink-0">
              {sessionId.slice(0, 8)}
            </span>
          )}
        </div>

        {/* Canvas area */}
        <div className="flex-1 flex items-center justify-center overflow-auto p-4">
          {frame ? (
            <canvas
              ref={canvasRef}
              className="max-w-full max-h-full rounded shadow-2xl"
              style={{ imageRendering: 'auto' }}
            />
          ) : (
            <div className="flex flex-col items-center text-center">
              {/* Monitor icon */}
              <div className="w-16 h-16 rounded-2xl bg-slate-800 flex items-center justify-center mb-4">
                <svg
                  className="w-8 h-8 text-slate-600"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  strokeWidth={1}
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M9 17.25v1.007a3 3 0 01-.879 2.122L7.5 21h9l-.621-.621A3 3 0 0115 18.257V17.25m6-12V15a2.25 2.25 0 01-2.25 2.25H5.25A2.25 2.25 0 013 15V5.25A2.25 2.25 0 015.25 3h13.5A2.25 2.25 0 0121 5.25z"
                  />
                </svg>
              </div>
              <p className="text-slate-500 text-sm font-medium mb-1">
                Browser view will appear here
              </p>
              <p className="text-slate-600 text-xs">
                Paste a job URL to start
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
