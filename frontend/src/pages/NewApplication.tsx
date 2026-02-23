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
      <h1 className="text-2xl font-bold text-slate-900 mb-1" style={{ fontFamily: "'Syne', sans-serif" }}>
        New Application
      </h1>
      <p className="text-sm text-slate-500 mb-6">Paste a job URL and let the agents handle the rest.</p>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1.5">Job Posting URL</label>
            <input
              type="url"
              value={url}
              onChange={e => setUrl(e.target.value)}
              placeholder="https://greenhouse.io/jobs/..."
              required
              className="w-full bg-white border border-slate-200 rounded-lg px-4 py-2.5 text-slate-900 placeholder-slate-400 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-400 transition-colors"
            />
          </div>
          <button
            type="submit"
            disabled={status === 'running'}
            className="w-full bg-[#E8503A] hover:bg-[#d4442f] disabled:opacity-50 text-white py-2.5 rounded-lg text-sm font-medium transition-colors shadow-sm">
            {status === 'running' ? (
              <span className="inline-flex items-center gap-2">
                <svg className="w-4 h-4 animate-spin" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                </svg>
                Running Pipeline...
              </span>
            ) : 'Start Application'}
          </button>
        </form>
      </div>

      {log.length > 0 && (
        <div className="mt-4 bg-white rounded-xl border border-slate-200 shadow-sm p-5 font-mono text-sm space-y-1.5">
          {log.map((l, i) => (
            <div key={i} className="text-slate-600 flex items-start gap-2">
              <span className="text-slate-300 select-none shrink-0">$</span>
              {l}
            </div>
          ))}
        </div>
      )}

      {error && (
        <div className="mt-4 bg-red-50 border border-red-200 rounded-xl p-4 text-red-700 text-sm flex items-start gap-3">
          <svg className="w-5 h-5 text-red-500 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
          </svg>
          {error}
        </div>
      )}
    </div>
  )
}
