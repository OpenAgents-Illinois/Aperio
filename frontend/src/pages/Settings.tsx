import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { settingsApi } from '../api'

export default function Settings() {
  const [apiKey, setApiKey] = useState('')
  const [apiKeySet, setApiKeySet] = useState(false)
  const [warnThreshold, setWarnThreshold] = useState(0.75)
  const [blockThreshold, setBlockThreshold] = useState(0.40)
  const [saved, setSaved] = useState(false)
  const [saveError, setSaveError] = useState<string | null>(null)

  useEffect(() => {
    settingsApi.get().then(data => {
      setApiKeySet(data.openai_api_key_set)
      setWarnThreshold(data.confidence_threshold_warn)
      setBlockThreshold(data.confidence_threshold_block)
    }).catch(() => {})
  }, [])

  const handleSave = async () => {
    setSaveError(null)
    try {
      const payload: Record<string, unknown> = {
        confidence_threshold_warn: warnThreshold,
        confidence_threshold_block: blockThreshold,
      }
      if (apiKey) payload.openai_api_key = apiKey
      await settingsApi.update(payload)
      if (apiKey) setApiKeySet(true)
      setApiKey('')
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    } catch {
      setSaveError('Failed to save settings.')
    }
  }

  const inputClass = "w-full bg-white border border-slate-200 rounded-lg px-4 py-2.5 text-slate-900 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-400 transition-colors"
  const labelClass = "block text-sm font-medium text-slate-700 mb-1.5"

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col items-center px-4 py-12" style={{ fontFamily: "'DM Sans', sans-serif" }}>
    <div className="w-full max-w-lg">
      <Link to="/app" className="inline-flex items-center gap-1.5 text-sm text-slate-500 hover:text-slate-700 mb-6 transition-colors">
        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 19.5L8.25 12l7.5-7.5" />
        </svg>
        Back to workspace
      </Link>
      <h1 className="text-2xl font-bold text-slate-900 mb-1" style={{ fontFamily: "'Syne', sans-serif" }}>
        Settings
      </h1>
      <p className="text-sm text-slate-500 mb-6">Configure your API credentials and confidence thresholds.</p>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
        <div className="space-y-6">
          <div>
            <label className={labelClass}>OpenAI API Key</label>
            <input type="password" value={apiKey} onChange={e => setApiKey(e.target.value)}
              placeholder={apiKeySet ? '••••••••  (key is set — paste to replace)' : 'sk-...'}
              className={inputClass} />
            {apiKeySet && !apiKey && (
              <p className="text-xs text-emerald-600 mt-1.5 flex items-center gap-1">
                <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                </svg>
                API key is configured on the backend.
              </p>
            )}
            {!apiKeySet && (
              <p className="text-xs text-amber-600 mt-1.5">No API key set — the agents will not work without one.</p>
            )}
          </div>

          <div className="border-t border-slate-100 pt-6">
            <h3 className="text-sm font-semibold text-slate-900 mb-4">Confidence Thresholds</h3>

            <div className="space-y-5">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-sm text-slate-600">Warn Threshold</label>
                  <span className="text-sm font-mono font-medium text-amber-600 bg-amber-50 px-2 py-0.5 rounded">
                    {Math.round(warnThreshold * 100)}%
                  </span>
                </div>
                <input type="range" min={0} max={1} step={0.05} value={warnThreshold}
                  onChange={e => setWarnThreshold(Number(e.target.value))}
                  className="w-full accent-amber-500" />
                <p className="text-xs text-slate-400 mt-1">Fields below this score are highlighted for review.</p>
              </div>

              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-sm text-slate-600">Block Threshold</label>
                  <span className="text-sm font-mono font-medium text-red-600 bg-red-50 px-2 py-0.5 rounded">
                    {Math.round(blockThreshold * 100)}%
                  </span>
                </div>
                <input type="range" min={0} max={1} step={0.05} value={blockThreshold}
                  onChange={e => setBlockThreshold(Number(e.target.value))}
                  className="w-full accent-red-500" />
                <p className="text-xs text-slate-400 mt-1">Fields below this score block submission until reviewed.</p>
              </div>
            </div>
          </div>

          <button onClick={handleSave}
            className="w-full bg-[#E8503A] hover:bg-[#d4442f] text-white py-2.5 rounded-lg text-sm font-medium transition-colors shadow-sm">
            Save Settings
          </button>

          {saved && (
            <div className="flex items-center gap-2 text-emerald-600 text-sm justify-center">
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
              </svg>
              Settings saved.
            </div>
          )}
          {saveError && (
            <div className="flex items-center gap-2 text-red-500 text-sm justify-center">
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
              </svg>
              {saveError}
            </div>
          )}
        </div>
      </div>
    </div>
    </div>
  )
}
