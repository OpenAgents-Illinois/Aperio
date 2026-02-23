import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { applicationsApi } from '../api'

const STATUS_CONFIG: Record<string, { dot: string; bg: string; text: string; label: string }> = {
  queued:     { dot: 'bg-slate-400',  bg: 'bg-slate-50',   text: 'text-slate-600',  label: 'Queued' },
  running:    { dot: 'bg-blue-500',   bg: 'bg-blue-50',    text: 'text-blue-700',   label: 'Running' },
  previewing: { dot: 'bg-amber-500',  bg: 'bg-amber-50',   text: 'text-amber-700',  label: 'Review' },
  submitted:  { dot: 'bg-emerald-500', bg: 'bg-emerald-50', text: 'text-emerald-700', label: 'Submitted' },
  tracking:   { dot: 'bg-indigo-500', bg: 'bg-indigo-50',  text: 'text-indigo-700', label: 'Tracking' },
}

const TRACKER_LABELS: Record<string, string> = {
  applied: 'Applied',
  phone_screen: 'Phone Screen',
  interview: 'Interview',
  offer: 'Offer',
  rejected: 'Rejected',
  withdrawn: 'Withdrawn',
}

export default function Dashboard() {
  const [apps, setApps] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    applicationsApi.list()
      .then(setApps)
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  const submitted = apps.filter(a => a.status === 'submitted' || a.status === 'tracking')
  const reviewing = apps.filter(a => a.status === 'previewing')
  const offers = apps.filter(a => a.tracker_status === 'offer')

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-slate-900" style={{ fontFamily: "'Syne', sans-serif" }}>
            Dashboard
          </h1>
          <p className="text-sm text-slate-500 mt-1">Track your applications and pipeline activity.</p>
        </div>
        <Link to="/apply"
          className="inline-flex items-center gap-2 bg-[#E8503A] hover:bg-[#d4442f] text-white px-4 py-2.5 rounded-lg text-sm font-medium transition-colors shadow-sm">
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 4v16m8-8H4" />
          </svg>
          New Application
        </Link>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-3 gap-5 mb-8">
        <StatCard
          label="Applications Sent"
          value={submitted.length}
          change={submitted.length > 0 ? `${submitted.length} total` : 'None yet'}
          icon="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
          color="indigo"
        />
        <StatCard
          label="Awaiting Review"
          value={reviewing.length}
          change={reviewing.length > 0 ? 'Needs attention' : 'All clear'}
          icon="M15 12a3 3 0 11-6 0 3 3 0 016 0z M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"
          color="amber"
        />
        <StatCard
          label="Offers Received"
          value={offers.length}
          change={offers.length > 0 ? 'Congratulations!' : 'Keep going'}
          icon="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z"
          color="emerald"
        />
      </div>

      {/* Recent Applications */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
        <div className="px-6 py-4 border-b border-slate-100 flex items-center justify-between">
          <h2 className="text-sm font-semibold text-slate-900">Recent Applications</h2>
          <span className="text-xs text-slate-400">{apps.length} total</span>
        </div>

        {loading ? (
          <div className="px-6 py-12 text-center text-slate-400 text-sm">Loading applications...</div>
        ) : apps.length === 0 ? (
          <div className="px-6 py-16 text-center">
            <div className="w-12 h-12 rounded-full bg-slate-100 flex items-center justify-center mx-auto mb-4">
              <svg className="w-6 h-6 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
              </svg>
            </div>
            <p className="text-slate-600 font-medium mb-1">No applications yet</p>
            <p className="text-sm text-slate-400 mb-4">Start by pasting a job URL to kick off the agent pipeline.</p>
            <Link to="/apply"
              className="inline-flex items-center gap-1.5 text-sm font-medium text-[#E8503A] hover:text-[#d4442f] transition-colors">
              Create your first application
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3" />
              </svg>
            </Link>
          </div>
        ) : (
          <div className="divide-y divide-slate-100">
            {apps.map(app => {
              const cfg = STATUS_CONFIG[app.status] ?? STATUS_CONFIG.queued
              return (
                <Link key={app.id} to={`/applications/${app.id}`}
                  className="flex items-center gap-4 px-6 py-4 hover:bg-slate-50 transition-colors group">
                  {/* Company initial */}
                  <div className="w-9 h-9 rounded-lg bg-slate-100 flex items-center justify-center text-sm font-semibold text-slate-500 shrink-0">
                    {(app.job?.company ?? 'J').charAt(0).toUpperCase()}
                  </div>

                  {/* Details */}
                  <div className="flex-1 min-w-0">
                    <div className="text-sm font-medium text-slate-900 truncate group-hover:text-[#E8503A] transition-colors">
                      {app.job?.title ?? 'Unknown Role'}
                    </div>
                    <div className="text-xs text-slate-400 mt-0.5">
                      {app.job?.company ?? 'Unknown Company'}
                      {app.tracker_status && (
                        <span className="ml-2 text-slate-300">&middot;</span>
                      )}
                      {app.tracker_status && (
                        <span className="ml-2">{TRACKER_LABELS[app.tracker_status] ?? app.tracker_status}</span>
                      )}
                    </div>
                  </div>

                  {/* Status pill */}
                  <div className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${cfg.bg} ${cfg.text}`}>
                    <span className={`w-1.5 h-1.5 rounded-full ${cfg.dot} ${app.status === 'running' ? 'animate-pulse' : ''}`} />
                    {cfg.label}
                  </div>

                  {/* Arrow */}
                  <svg className="w-4 h-4 text-slate-300 group-hover:text-slate-500 transition-colors shrink-0"
                    fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M8.25 4.5l7.5 7.5-7.5 7.5" />
                  </svg>
                </Link>
              )
            })}
          </div>
        )}
      </div>

      {/* Quick Actions */}
      <div className="grid grid-cols-2 gap-4 mt-6">
        <Link to="/profile"
          className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 hover:border-slate-300 hover:shadow transition-all group">
          <div className="flex items-center gap-3 mb-2">
            <div className="w-8 h-8 rounded-lg bg-indigo-50 flex items-center justify-center">
              <svg className="w-4 h-4 text-indigo-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
            </div>
            <span className="text-sm font-medium text-slate-900 group-hover:text-indigo-600 transition-colors">Update Profile</span>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">Keep your resume data and preferences current for better tailoring.</p>
        </Link>

        <Link to="/settings"
          className="bg-white rounded-xl border border-slate-200 shadow-sm p-5 hover:border-slate-300 hover:shadow transition-all group">
          <div className="flex items-center gap-3 mb-2">
            <div className="w-8 h-8 rounded-lg bg-amber-50 flex items-center justify-center">
              <svg className="w-4 h-4 text-amber-600" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.066 2.573c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.573 1.066c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.066-2.573c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
            </div>
            <span className="text-sm font-medium text-slate-900 group-hover:text-amber-600 transition-colors">Configure Settings</span>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">Set your API key and confidence thresholds for the review gate.</p>
        </Link>
      </div>
    </div>
  )
}

function StatCard({ label, value, change, icon, color }: {
  label: string; value: number; change: string; icon: string; color: 'indigo' | 'amber' | 'emerald'
}) {
  const colors = {
    indigo:  { bg: 'bg-indigo-50',  icon: 'text-indigo-600',  ring: 'ring-indigo-100' },
    amber:   { bg: 'bg-amber-50',   icon: 'text-amber-600',   ring: 'ring-amber-100' },
    emerald: { bg: 'bg-emerald-50', icon: 'text-emerald-600', ring: 'ring-emerald-100' },
  }
  const c = colors[color]

  return (
    <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-5">
      <div className="flex items-center justify-between mb-3">
        <span className="text-sm text-slate-500">{label}</span>
        <div className={`w-8 h-8 rounded-lg ${c.bg} ring-1 ${c.ring} flex items-center justify-center`}>
          <svg className={`w-4 h-4 ${c.icon}`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d={icon} />
          </svg>
        </div>
      </div>
      <div className="text-3xl font-bold text-slate-900" style={{ fontFamily: "'Syne', sans-serif" }}>
        {value}
      </div>
      <div className="text-xs text-slate-400 mt-1">{change}</div>
    </div>
  )
}
