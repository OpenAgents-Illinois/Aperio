import { useState } from 'react'
import { profilesApi } from '../api'

export default function ProfileSetup() {
  const [form, setForm] = useState({
    name: '', email: '', phone: '', location: '', linkedin_url: '',
    skills: '', preferences_json: { salary: '', remote_type: 'hybrid' },
  })
  const [saved, setSaved] = useState(false)

  const handleChange = (field: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setForm(prev => ({ ...prev, [field]: e.target.value }))
  }

  const handleSave = async () => {
    await profilesApi.create({
      ...form,
      skills: form.skills.split(',').map(s => s.trim()).filter(Boolean),
    })
    setSaved(true)
  }

  const inputClass = "w-full bg-gray-900 border border-gray-700 rounded-lg px-4 py-2 text-white focus:outline-none focus:border-indigo-500"
  const labelClass = "block text-sm text-gray-400 mb-1"

  return (
    <div className="max-w-lg">
      <h1 className="text-2xl font-bold mb-6">Your Profile</h1>
      <div className="space-y-4">
        {[
          { label: 'Full Name', field: 'name', type: 'text' },
          { label: 'Email', field: 'email', type: 'email' },
          { label: 'Phone', field: 'phone', type: 'tel' },
          { label: 'Location (City, State)', field: 'location', type: 'text' },
          { label: 'LinkedIn URL', field: 'linkedin_url', type: 'url' },
          { label: 'Skills (comma-separated)', field: 'skills', type: 'text' },
        ].map(({ label, field, type }) => (
          <div key={field}>
            <label className={labelClass}>{label}</label>
            <input type={type} value={(form as any)[field]} onChange={handleChange(field)} className={inputClass} />
          </div>
        ))}

        <div>
          <label className={labelClass}>Work Preference</label>
          <select value={form.preferences_json.remote_type}
            onChange={e => setForm(p => ({ ...p, preferences_json: { ...p.preferences_json, remote_type: e.target.value }}))}
            className={inputClass}>
            <option value="remote">Remote</option>
            <option value="hybrid">Hybrid</option>
            <option value="onsite">On-site</option>
          </select>
        </div>

        <button onClick={handleSave}
          className="w-full bg-indigo-600 hover:bg-indigo-500 text-white py-2 rounded-lg">
          Save Profile
        </button>

        {saved && <p className="text-green-400 text-sm text-center">Profile saved.</p>}
      </div>
    </div>
  )
}
