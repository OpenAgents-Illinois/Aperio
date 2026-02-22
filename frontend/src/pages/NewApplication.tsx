import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { jobsApi, pipelineApi } from '../api'

const PROFILE_ID = 1  // TODO: replace with profile selector once profile page is built

export default function NewApplication() {
  const [url, setUrl] = useState('')
  const [status, setStatus] = useState<'idle' | 'running' | 'error'>('idle')
  const [log, setLog] = useState<string[]>([])
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const addLog = (msg: string) => setLog(prev => [...prev, msg])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setStatus('running')
    setLog([])
    setError('')

    try {
      addLog('Creating job entry...')
      const job = await jobsApi.create(url)

      addLog('Running agent pipeline...')
      addLog('\u21b3 Planning Agent analyzing job description...')
      addLog('\u21b3 Job Research Agent scraping ATS structure...')
      addLog('\u21b3 Resume, Cover Letter & Answer Agents running in parallel...')
      addLog('\u21b3 Synthesis Agent assembling submission package...')

      const result = await pipelineApi.run(job.id, PROFILE_ID)
      addLog('\u2713 Pipeline complete.')

      navigate(`/preview/${result.application_id}`)
    } catch (err: any) {
      setStatus('error')
      setError(err?.response?.data?.detail ?? String(err))
    }
  }

  return (
    <div className="max-w-xl">
      <h1 className="text-2xl font-bold mb-6">New Application</h1>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm text-gray-400 mb-1">Job Posting URL</label>
          <input
            type="url"
            value={url}
            onChange={e => setUrl(e.target.value)}
            placeholder="https://greenhouse.io/jobs/..."
            required
            className="w-full bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 text-white placeholder-gray-600 focus:outline-none focus:border-indigo-500"
          />
        </div>
        <button
          type="submit"
          disabled={status === 'running'}
          className="w-full bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white py-2 rounded-lg">
          {status === 'running' ? 'Running...' : 'Start Application'}
        </button>
      </form>

      {log.length > 0 && (
        <div className="mt-6 bg-gray-900 border border-gray-800 rounded-xl p-4 font-mono text-sm space-y-1">
          {log.map((l, i) => (
            <div key={i} className="text-gray-300">{l}</div>
          ))}
        </div>
      )}

      {error && (
        <div className="mt-4 bg-red-950 border border-red-800 rounded-xl p-4 text-red-300 text-sm">
          {error}
        </div>
      )}
    </div>
  )
}
