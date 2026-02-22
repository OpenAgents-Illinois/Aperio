import { useState } from 'react'
import { profilesApi } from '../api'

export default function ProfileSetup() {
  const [form, setForm] = useState({
    name: '', email: '', phone: '', location: '', linkedin_url: '',
    skills: '', resume_path: '', preferences_json: { salary: '', remote_type: 'hybrid' },
  })
  const [saved, setSaved] = useState(false)
  const [saveError, setSaveError] = useState<string | null>(null)
  const [uploadedFileName, setUploadedFileName] = useState<string | null>(null)
  const [uploading, setUploading] = useState(false)
  const [pendingFile, setPendingFile] = useState<File | null>(null)

  const handleChange = (field: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    setForm(prev => ({ ...prev, [field]: e.target.value }))
  }

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setPendingFile(file)
      setUploadedFileName(file.name)
    }
  }

  const handleSave = async () => {
    setSaveError(null)
    try {
      const { resume_path, ...rest } = form as any
      const created = await profilesApi.create({
        ...rest,
        skills: form.skills.split(',').map((s: string) => s.trim()).filter(Boolean),
      })
      if (pendingFile && created?.id) {
        setUploading(true)
        await profilesApi.uploadResume(created.id, pendingFile)
        setUploading(false)
      } else if (resume_path && created?.id) {
        await profilesApi.setResumePath(created.id, resume_path)
      }
      setSaved(true)
      setTimeout(() => setSaved(false), 3000)
    } catch (err: any) {
      setUploading(false)
      setSaveError(err?.response?.data?.detail || 'Failed to save profile. Check your resume path.')
    }
  }

  const inputClass = "w-full bg-white border border-slate-200 rounded-lg px-4 py-2.5 text-slate-900 text-sm placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-400 transition-colors"
  const labelClass = "block text-sm font-medium text-slate-700 mb-1.5"

  return (
    <div className="max-w-lg">
      <h1 className="text-2xl font-bold text-slate-900 mb-1" style={{ fontFamily: "'Syne', sans-serif" }}>
        Your Profile
      </h1>
      <p className="text-sm text-slate-500 mb-6">This data feeds into the resume and cover letter agents.</p>

      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
        <div className="space-y-4">
          {[
            { label: 'Full Name', field: 'name', type: 'text', placeholder: 'Jane Doe' },
            { label: 'Email', field: 'email', type: 'email', placeholder: 'jane@example.com' },
            { label: 'Phone', field: 'phone', type: 'tel', placeholder: '555-1234' },
            { label: 'Location (City, State)', field: 'location', type: 'text', placeholder: 'San Francisco, CA' },
            { label: 'LinkedIn URL', field: 'linkedin_url', type: 'url', placeholder: 'https://linkedin.com/in/...' },
            { label: 'Skills (comma-separated)', field: 'skills', type: 'text', placeholder: 'Python, SQL, FastAPI' },
          ].map(({ label, field, type, placeholder }) => (
            <div key={field}>
              <label className={labelClass}>{label}</label>
              <input type={type} value={(form as any)[field]} onChange={handleChange(field)}
                placeholder={placeholder} className={inputClass} />
            </div>
          ))}

          {/* Resume upload */}
          <div>
            <label className={labelClass}>Resume</label>
            <div className="flex items-center gap-3">
              <label className="cursor-pointer flex items-center gap-2 bg-slate-50 border border-slate-200 hover:border-indigo-400 text-slate-700 text-sm px-4 py-2.5 rounded-lg transition-colors">
                <svg className="w-4 h-4 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
                </svg>
                {uploadedFileName ? uploadedFileName : 'Choose file (PDF or DOCX)'}
                <input type="file" accept=".pdf,.docx" className="hidden" onChange={handleFileChange} />
              </label>
              {uploadedFileName && (
                <button onClick={() => { setPendingFile(null); setUploadedFileName(null) }}
                  className="text-xs text-slate-400 hover:text-red-500 transition-colors">
                  Remove
                </button>
              )}
            </div>
            <p className="text-xs text-slate-400 mt-1">Or paste a local file path below</p>
          </div>

          {/* Resume path fallback */}
          <div>
            <label className={labelClass}>Resume File Path</label>
            <input type="text" value={(form as any).resume_path} onChange={handleChange('resume_path')}
              placeholder="/Users/you/Documents/resume.pdf" className={inputClass} />
          </div>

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

          <button onClick={handleSave} disabled={uploading}
            className="w-full bg-[#E8503A] hover:bg-[#d4442f] disabled:opacity-50 text-white py-2.5 rounded-lg text-sm font-medium transition-colors shadow-sm mt-2">
            {uploading ? 'Uploading...' : 'Save Profile'}
          </button>

          {saved && (
            <div className="flex items-center gap-2 text-emerald-600 text-sm justify-center">
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
              </svg>
              Profile saved successfully.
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
  )
}
