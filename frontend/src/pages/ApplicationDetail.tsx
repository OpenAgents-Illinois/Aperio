import { useParams } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { applicationsApi } from '../api'

export default function ApplicationDetail() {
  const { appId } = useParams<{ appId: string }>()
  const [app, setApp] = useState<any>(null)

  useEffect(() => {
    applicationsApi.get(Number(appId)).then(setApp).catch(console.error)
  }, [appId])

  if (!app) return <div className="text-gray-400">Loading...</div>

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold mb-4">Application #{app.id}</h1>
      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 space-y-3">
        <div><span className="text-gray-400 text-sm">Status:</span> <span className="text-white">{app.status}</span></div>
        <div><span className="text-gray-400 text-sm">Job ID:</span> <span className="text-white">{app.job_id}</span></div>
        {app.resume_version && (
          <div>
            <span className="text-gray-400 text-sm block mb-1">Resume:</span>
            <pre className="text-sm text-gray-300 bg-gray-950 rounded-lg p-3 whitespace-pre-wrap">{app.resume_version}</pre>
          </div>
        )}
        {app.cover_letter_version && (
          <div>
            <span className="text-gray-400 text-sm block mb-1">Cover Letter:</span>
            <pre className="text-sm text-gray-300 bg-gray-950 rounded-lg p-3 whitespace-pre-wrap">{app.cover_letter_version}</pre>
          </div>
        )}
      </div>
    </div>
  )
}
