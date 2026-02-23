/**
 * WorkspacePage -- Split-panel layout for live browser sessions.
 *
 * Left panel:  activity feed, URL input, corrections, status bar.
 * Right panel: live browser view via BrowserBase iframe.
 *
 * On mount, fetches the user's profile. If no profile exists, shows a
 * prompt to set one up before allowing job applications.
 */
import { useCallback, useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { profilesApi } from '../api'
import { useSession } from '../hooks/useSession'
import type { LogEntry, SessionStatus } from '../hooks/useSession'

/* ------------------------------------------------------------------ */
/*  Constants                                                          */
/* ------------------------------------------------------------------ */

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
    liveUrl,
    connect,
    startSession,
    sendCorrection,
    pause,
    resume,
    disconnect,
  } = useSession()

  /* ---- Profile state ----------------------------------------------- */
  const [profile, setProfile] = useState<{ id: number; name: string } | null>(null)
  const [profileLoading, setProfileLoading] = useState(true)

  useEffect(() => {
    profilesApi.list()
      .then((profiles) => {
        if (profiles.length > 0) {
          setProfile({ id: profiles[0].id, name: profiles[0].name })
        }
      })
      .catch(() => {})
      .finally(() => setProfileLoading(false))
  }, [])

  /* ---- Local UI state -------------------------------------------- */
  const [url, setUrl] = useState('')
  const [correction, setCorrection] = useState('')

  /* ---- Refs ------------------------------------------------------ */
  const logsEndRef = useRef<HTMLDivElement>(null)

  /* ---- Derived flags --------------------------------------------- */
  const isActive = status === 'running' || status === 'paused' || status === 'connecting'
  const canStart = !isActive && profile !== null

  /* ---- Auto-scroll logs ------------------------------------------ */
  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [logs])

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
      if (!url.trim() || !profile) return
      connect()
      // Small delay to let the WebSocket connect before sending start.
      setTimeout(() => {
        startSession(url.trim(), profile.id)
      }, 300)
    },
    [url, profile, connect, startSession],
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

          <div className="flex items-center gap-1">
            <Link
              to="/profile"
              className="w-8 h-8 rounded-lg flex items-center justify-center text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition-colors"
              title="Profile"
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
                <path d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0A17.933 17.933 0 0112 21.75c-2.676 0-5.216-.584-7.499-1.632z" />
              </svg>
            </Link>
            <Link
              to="/settings"
              className="w-8 h-8 rounded-lg flex items-center justify-center text-slate-400 hover:text-slate-600 hover:bg-slate-100 transition-colors"
              title="Settings"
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
        </div>

        {/* Profile banner */}
        {!profileLoading && !profile && (
          <div className="px-5 py-3 bg-amber-50 border-b border-amber-100">
            <div className="flex items-start gap-2">
              <svg className="w-4 h-4 text-amber-500 mt-0.5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z" />
              </svg>
              <div>
                <p className="text-sm font-medium text-amber-800">Profile required</p>
                <p className="text-xs text-amber-600 mt-0.5">
                  Set up your profile before applying to jobs.
                </p>
                <Link
                  to="/profile"
                  className="inline-flex items-center gap-1 text-xs font-medium mt-1.5 px-3 py-1 rounded-md text-white transition-colors"
                  style={{ background: ACCENT }}
                >
                  Set up profile
                  <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M8.25 4.5l7.5 7.5-7.5 7.5" />
                  </svg>
                </Link>
              </div>
            </div>
          </div>
        )}

        {/* Active profile indicator */}
        {profile && (
          <div className="px-5 py-2 bg-slate-50 border-b border-slate-100 flex items-center justify-between">
            <div className="flex items-center gap-2 text-xs text-slate-500">
              <span className="w-2 h-2 rounded-full bg-emerald-500" />
              <span>Profile: <span className="font-medium text-slate-700">{profile.name}</span></span>
            </div>
            <Link to="/profile" className="text-xs text-slate-400 hover:text-slate-600 transition-colors">
              Edit
            </Link>
          </div>
        )}

        {/* URL input bar */}
        <form onSubmit={handleGo} className="px-5 py-3 border-b border-slate-100">
          <div className="flex gap-2">
            <input
              type="url"
              value={url}
              onChange={e => setUrl(e.target.value)}
              placeholder="https://greenhouse.io/jobs/..."
              required
              disabled={!canStart}
              className="flex-1 bg-slate-50 border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-400 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            />
            <button
              type="submit"
              disabled={!canStart}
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
      <div className="flex-1 bg-white flex flex-col min-w-0">

        {/* Toolbar */}
        <div className="flex items-center gap-4 px-5 py-3 border-b border-slate-200 bg-white">
          <div className="flex items-center gap-2 text-xs text-slate-500 truncate min-w-0">
            {url ? (
              <>
                <svg
                  className="w-3.5 h-3.5 shrink-0 text-slate-400"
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
              <span className="text-slate-400">No URL</span>
            )}
          </div>
          {sessionId && (
            <span className="text-[10px] font-mono text-slate-500 bg-slate-100 px-2 py-0.5 rounded shrink-0">
              {sessionId.slice(0, 8)}
            </span>
          )}
        </div>

        {/* Live view area — scaled up for readability */}
        <div className="flex-1 flex items-center justify-center overflow-hidden bg-slate-50">
          {liveUrl ? (
            <div className="w-full h-full overflow-hidden">
              <iframe
                src={liveUrl}
                className="border-0"
                sandbox="allow-same-origin allow-scripts"
                allow="clipboard-read; clipboard-write"
                style={{
                  width: '66.67%',
                  height: '66.67%',
                  transform: 'scale(1.5)',
                  transformOrigin: 'top left',
                }}
              />
            </div>
          ) : (
            <div className="flex flex-col items-center text-center">
              {/* Monitor icon */}
              <div className="w-16 h-16 rounded-2xl bg-slate-100 flex items-center justify-center mb-4">
                <svg
                  className="w-8 h-8 text-slate-400"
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
              <p className="text-slate-400 text-xs">
                Paste a job URL to start
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
