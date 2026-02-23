import { useParams } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { applicationsApi } from '../api'

const STATUS_CONFIG: Record<string, { dot: string; bg: string; text: string; label: string }> = {
  queued:     { dot: 'bg-slate-400',  bg: 'bg-slate-50',   text: 'text-slate-600',  label: 'Queued' },
  running:    { dot: 'bg-blue-500',   bg: 'bg-blue-50',    text: 'text-blue-700',   label: 'Running' },
  previewing: { dot: 'bg-amber-500',  bg: 'bg-amber-50',   text: 'text-amber-700',  label: 'Review' },
  submitted:  { dot: 'bg-emerald-500', bg: 'bg-emerald-50', text: 'text-emerald-700', label: 'Submitted' },
  tracking:   { dot: 'bg-indigo-500', bg: 'bg-indigo-50',  text: 'text-indigo-700', label: 'Tracking' },
}

export default function ApplicationDetail() {
  const { appId } = useParams<{ appId: string }>()
  const [app, setApp] = useState<any>(null)

  useEffect(() => {
    applicationsApi.get(Number(appId)).then(setApp).catch(console.error)
  }, [appId])

  if (!app) return <div className="text-slate-400 text-sm">Loading...</div>

  const cfg = STATUS_CONFIG[app.status] ?? STATUS_CONFIG.queued

  return (
    <div className="max-w-2xl">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-slate-900" style={{ fontFamily: "'Syne', sans-serif" }}>
          Application #{app.id}
        </h1>
        <div className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${cfg.bg} ${cfg.text}`}>
          <span className={`w-1.5 h-1.5 rounded-full ${cfg.dot}`} />
          {cfg.label}
        </div>
      </div>

      <div className="bg-white border border-slate-200 rounded-xl shadow-sm p-6 space-y-5">
        <div className="flex items-center gap-4 pb-4 border-b border-slate-100">
          <div className="w-10 h-10 rounded-lg bg-slate-100 flex items-center justify-center text-sm font-semibold text-slate-500">
            {(app.job?.company ?? 'J').charAt(0).toUpperCase()}
          </div>
          <div>
            <div className="text-sm font-medium text-slate-900">{app.job?.title ?? 'Unknown Role'}</div>
            <div className="text-xs text-slate-400">{app.job?.company ?? 'Unknown Company'} &middot; Job #{app.job_id}</div>
          </div>
        </div>

        {app.resume_version && (
          <div>
            <div className="flex items-center gap-2 mb-2">
              <svg className="w-4 h-4 text-indigo-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
              </svg>
              <span className="text-sm font-medium text-slate-700">Resume</span>
            </div>
            <pre className="text-sm text-slate-600 bg-slate-50 rounded-lg p-4 whitespace-pre-wrap border border-slate-100 leading-relaxed">
              {app.resume_version}
            </pre>
          </div>
        )}

        {app.cover_letter_version && (
          <div>
            <div className="flex items-center gap-2 mb-2">
              <svg className="w-4 h-4 text-indigo-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M21.75 6.75v10.5a2.25 2.25 0 01-2.25 2.25h-15a2.25 2.25 0 01-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0019.5 4.5h-15a2.25 2.25 0 00-2.25 2.25m19.5 0v.243a2.25 2.25 0 01-1.07 1.916l-7.5 4.615a2.25 2.25 0 01-2.36 0L3.32 8.91a2.25 2.25 0 01-1.07-1.916V6.75" />
              </svg>
              <span className="text-sm font-medium text-slate-700">Cover Letter</span>
            </div>
            <pre className="text-sm text-slate-600 bg-slate-50 rounded-lg p-4 whitespace-pre-wrap border border-slate-100 leading-relaxed">
              {app.cover_letter_version}
            </pre>
          </div>
        )}
      </div>
    </div>
  )
}
