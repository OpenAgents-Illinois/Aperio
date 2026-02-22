import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { applicationsApi } from '../api'
import ApplicationCard from '../components/ApplicationCard'

const STAGES = ['queued', 'previewing', 'submitted', 'tracking']

export default function Dashboard() {
  const [apps, setApps] = useState<any[]>([])

  useEffect(() => {
    applicationsApi.list().then(setApps).catch(console.error)
  }, [])

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-2xl font-bold">Applications</h1>
        <Link to="/apply"
          className="bg-indigo-600 hover:bg-indigo-500 text-white px-4 py-2 rounded-lg text-sm">
          + New Application
        </Link>
      </div>

      <div className="grid grid-cols-4 gap-4">
        {STAGES.map(stage => (
          <div key={stage}>
            <div className="text-xs uppercase tracking-wider text-gray-500 mb-3">
              {stage} ({apps.filter(a => a.status === stage).length})
            </div>
            <div className="flex flex-col gap-3">
              {apps.filter(a => a.status === stage).map(app => (
                <ApplicationCard key={app.id} app={app} />
              ))}
            </div>
          </div>
        ))}
      </div>

      {apps.length === 0 && (
        <div className="text-center text-gray-500 mt-24">
          <p className="text-lg">No applications yet.</p>
          <Link to="/apply" className="text-indigo-400 underline mt-2 block">
            Start your first application &rarr;
          </Link>
        </div>
      )}
    </div>
  )
}
