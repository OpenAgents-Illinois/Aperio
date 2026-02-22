import { useState } from 'react'

export default function Settings() {
  const [apiKey, setApiKey] = useState(localStorage.getItem('aperio_api_key') ?? '')
  const [warnThreshold, setWarnThreshold] = useState(0.75)
  const [blockThreshold, setBlockThreshold] = useState(0.40)
  const [saved, setSaved] = useState(false)

  const handleSave = () => {
    localStorage.setItem('aperio_api_key', apiKey)
    setSaved(true)
    setTimeout(() => setSaved(false), 2000)
  }

  const inputClass = "w-full bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-indigo-500"
  const labelClass = "block text-sm text-gray-400 mb-1"

  return (
    <div className="max-w-lg">
      <h1 className="text-2xl font-bold mb-6">Settings</h1>
      <div className="space-y-6">
        <div>
          <label className={labelClass}>OpenAI API Key</label>
          <input type="password" value={apiKey} onChange={e => setApiKey(e.target.value)} className={inputClass} />
        </div>

        <div>
          <label className={labelClass}>Warn Threshold (yellow): {Math.round(warnThreshold * 100)}%</label>
          <input type="range" min={0} max={1} step={0.05} value={warnThreshold}
            onChange={e => setWarnThreshold(Number(e.target.value))} className="w-full" />
        </div>

        <div>
          <label className={labelClass}>Block Threshold (red): {Math.round(blockThreshold * 100)}%</label>
          <input type="range" min={0} max={1} step={0.05} value={blockThreshold}
            onChange={e => setBlockThreshold(Number(e.target.value))} className="w-full" />
        </div>

        <button onClick={handleSave}
          className="w-full bg-indigo-600 hover:bg-indigo-500 text-white py-2 rounded-lg">
          Save Settings
        </button>
        {saved && <p className="text-green-400 text-sm text-center">Saved.</p>}
      </div>
    </div>
  )
}
