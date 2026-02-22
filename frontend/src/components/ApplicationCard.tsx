import { Link } from 'react-router-dom'

const STATUS_COLORS: Record<string, string> = {
  queued: 'bg-gray-700 text-gray-300',
  running: 'bg-blue-900 text-blue-300 animate-pulse',
  previewing: 'bg-yellow-900 text-yellow-300',
  submitted: 'bg-green-900 text-green-300',
  tracking: 'bg-indigo-900 text-indigo-300',
}

const TRACKER_COLORS: Record<string, string> = {
  applied: 'text-blue-400',
  phone_screen: 'text-yellow-400',
  interview: 'text-orange-400',
  offer: 'text-green-400',
  rejected: 'text-red-400',
  withdrawn: 'text-gray-500',
}

export default function ApplicationCard({ app }: { app: any }) {
  return (
    <Link to={`/applications/${app.id}`}
      className="block bg-gray-900 border border-gray-800 rounded-xl p-4 hover:border-indigo-500 transition-colors">
      <div className="flex items-start justify-between">
        <div>
          <div className="font-semibold text-white">{app.job?.title ?? 'Unknown Role'}</div>
          <div className="text-sm text-gray-400">{app.job?.company ?? '\u2014'}</div>
        </div>
        <span className={`text-xs px-2 py-1 rounded-full ${STATUS_COLORS[app.status] ?? ''}`}>
          {app.status}
        </span>
      </div>
      {app.tracker_status && (
        <div className={`mt-2 text-sm ${TRACKER_COLORS[app.tracker_status] ?? ''}`}>
          {'\u25cf'} {app.tracker_status.replace('_', ' ')}
        </div>
      )}
    </Link>
  )
}
