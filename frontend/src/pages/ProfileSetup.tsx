import { useState } from 'react'
import { Link } from 'react-router-dom'
import { profilesApi } from '../api'

/* ------------------------------------------------------------------ */
/* Icon components — clean, thin-stroke style matching the reference   */
/* ------------------------------------------------------------------ */
const icons = {
  user: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.118a7.5 7.5 0 0114.998 0A17.933 17.933 0 0112 21.75c-2.676 0-5.216-.584-7.499-1.632z" />
    </svg>
  ),
  mail: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M21.75 6.75v10.5a2.25 2.25 0 01-2.25 2.25h-15a2.25 2.25 0 01-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0019.5 4.5h-15a2.25 2.25 0 00-2.25 2.25m19.5 0v.243a2.25 2.25 0 01-1.07 1.916l-7.5 4.615a2.25 2.25 0 01-2.36 0L3.32 8.91a2.25 2.25 0 01-1.07-1.916V6.75" />
    </svg>
  ),
  phone: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 6.75c0 8.284 6.716 15 15 15h2.25a2.25 2.25 0 002.25-2.25v-1.372c0-.516-.351-.966-.852-1.091l-4.423-1.106c-.44-.11-.902.055-1.173.417l-.97 1.293c-.282.376-.769.542-1.21.38a12.035 12.035 0 01-7.143-7.143c-.162-.441.004-.928.38-1.21l1.293-.97c.363-.271.527-.734.417-1.173L6.963 3.102a1.125 1.125 0 00-1.091-.852H4.5A2.25 2.25 0 002.25 4.5v2.25z" />
    </svg>
  ),
  pin: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M15 10.5a3 3 0 11-6 0 3 3 0 016 0z" />
      <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 10.5c0 7.142-7.5 11.25-7.5 11.25S4.5 17.642 4.5 10.5a7.5 7.5 0 1115 0z" />
    </svg>
  ),
  link: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M13.19 8.688a4.5 4.5 0 011.242 7.244l-4.5 4.5a4.5 4.5 0 01-6.364-6.364l1.757-1.757m13.35-.622l1.757-1.757a4.5 4.5 0 00-6.364-6.364l-4.5 4.5a4.5 4.5 0 001.242 7.244" />
    </svg>
  ),
  skills: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 00-2.455 2.456z" />
    </svg>
  ),
  doc: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
    </svg>
  ),
  dollar: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 6v12m-3-2.818l.879.659c1.171.879 3.07.879 4.242 0 1.172-.879 1.172-2.303 0-3.182C13.536 12.219 12.768 12 12 12c-.725 0-1.45-.22-2.003-.659-1.106-.879-1.106-2.303 0-3.182s2.9-.879 4.006 0l.415.33M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
    </svg>
  ),
  building: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 21h16.5M4.5 3h15M5.25 3v18m13.5-18v18M9 6.75h1.5m-1.5 3h1.5m-1.5 3h1.5m3-6H15m-1.5 3H15m-1.5 3H15M9 21v-3.375c0-.621.504-1.125 1.125-1.125h3.75c.621 0 1.125.504 1.125 1.125V21" />
    </svg>
  ),
  sparkle: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.129.166 2.27.293 3.423.379.35.026.67.21.865.501L12 21l2.755-4.133a1.14 1.14 0 01.865-.501 48.172 48.172 0 003.423-.379c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0012 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018z" />
    </svg>
  ),
  upload: (
    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
    </svg>
  ),
  check: (
    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 12.75l6 6 9-13.5" />
    </svg>
  ),
  x: (
    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
    </svg>
  ),
  back: (
    <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
      <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 19.5L8.25 12l7.5-7.5" />
    </svg>
  ),
}

/* ------------------------------------------------------------------ */
/* Section header — mimics the Confluence uppercase section labels      */
/* ------------------------------------------------------------------ */
function SectionHeader({ label }: { label: string }) {
  return (
    <div className="flex items-center gap-3 mb-4 mt-2">
      <span className="text-[11px] font-semibold tracking-[0.08em] uppercase text-slate-400">
        {label}
      </span>
      <div className="flex-1 h-px bg-slate-100" />
    </div>
  )
}

/* ------------------------------------------------------------------ */
/* Field row — icon on left, input on right                            */
/* ------------------------------------------------------------------ */
function FieldRow({
  icon,
  children,
}: {
  icon: React.ReactNode
  children: React.ReactNode
}) {
  return (
    <div className="flex items-start gap-3 group">
      <div className="mt-2.5 text-slate-400 group-focus-within:text-[#E8503A] transition-colors shrink-0">
        {icon}
      </div>
      <div className="flex-1 min-w-0">{children}</div>
    </div>
  )
}

/* ------------------------------------------------------------------ */
/* Main component                                                      */
/* ------------------------------------------------------------------ */
export default function ProfileSetup() {
  const [form, setForm] = useState({
    name: '', email: '', phone: '', location: '', linkedin_url: '',
    skills: '', resume_path: '', additional_info: '',
    preferences_json: { salary: '', remote_type: 'hybrid' },
  })
  const [saved, setSaved] = useState(false)
  const [saveError, setSaveError] = useState<string | null>(null)
  const [uploadedFileName, setUploadedFileName] = useState<string | null>(null)
  const [uploading, setUploading] = useState(false)
  const [pendingFile, setPendingFile] = useState<File | null>(null)

  const handleChange = (field: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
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

  const inputClass = "w-full bg-transparent border-0 border-b border-slate-200 px-0 py-2 text-slate-900 text-sm placeholder-slate-300 focus:outline-none focus:border-[#E8503A] transition-colors"
  const labelClass = "block text-[11px] font-medium text-slate-400 uppercase tracking-wide mb-0.5"

  // Initials for avatar
  const initials = form.name
    ? form.name.split(' ').map(w => w[0]).join('').toUpperCase().slice(0, 2)
    : '?'

  return (
    <div className="min-h-screen bg-[#FAFBFC] flex flex-col items-center px-4 py-10" style={{ fontFamily: "'DM Sans', sans-serif" }}>
      <div className="w-full max-w-xl">

        {/* Back link */}
        <Link to="/app" className="inline-flex items-center gap-1.5 text-sm text-slate-400 hover:text-slate-600 mb-8 transition-colors">
          {icons.back}
          Back to workspace
        </Link>

        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden">

          {/* ---- Identity header ---- */}
          <div className="px-8 pt-8 pb-6 flex flex-col items-center border-b border-slate-100">
            {/* Avatar circle */}
            <div className="w-20 h-20 rounded-full bg-gradient-to-br from-[#E8503A] to-[#F97316] flex items-center justify-center text-white text-2xl font-bold shadow-md mb-4"
              style={{ fontFamily: "'Syne', sans-serif" }}>
              {initials}
            </div>

            {/* Name input — large, centered */}
            <input
              type="text"
              value={form.name}
              onChange={handleChange('name')}
              placeholder="Your Full Name"
              className="text-center text-xl font-bold text-slate-900 bg-transparent border-0 border-b-2 border-transparent focus:border-[#E8503A] focus:outline-none w-full max-w-xs py-1 placeholder-slate-300 transition-colors"
              style={{ fontFamily: "'Syne', sans-serif" }}
            />
            <p className="text-xs text-slate-400 mt-2">This data feeds into the resume and cover letter agents.</p>
          </div>

          {/* ---- Form body ---- */}
          <div className="px-8 py-6 space-y-6">

            {/* CONTACT */}
            <div>
              <SectionHeader label="Contact" />
              <div className="space-y-4">
                <FieldRow icon={icons.mail}>
                  <label className={labelClass}>Email</label>
                  <input type="email" value={form.email} onChange={handleChange('email')}
                    placeholder="jane@example.com" className={inputClass} />
                </FieldRow>
                <FieldRow icon={icons.phone}>
                  <label className={labelClass}>Phone</label>
                  <input type="tel" value={form.phone} onChange={handleChange('phone')}
                    placeholder="(555) 123-4567" className={inputClass} />
                </FieldRow>
                <FieldRow icon={icons.pin}>
                  <label className={labelClass}>Location</label>
                  <input type="text" value={form.location} onChange={handleChange('location')}
                    placeholder="San Francisco, CA" className={inputClass} />
                </FieldRow>
                <FieldRow icon={icons.link}>
                  <label className={labelClass}>LinkedIn</label>
                  <input type="url" value={form.linkedin_url} onChange={handleChange('linkedin_url')}
                    placeholder="https://linkedin.com/in/..." className={inputClass} />
                </FieldRow>
              </div>
            </div>

            {/* SKILLS & EXPERIENCE */}
            <div>
              <SectionHeader label="Skills & Experience" />
              <div className="space-y-4">
                <FieldRow icon={icons.skills}>
                  <label className={labelClass}>Skills</label>
                  <input type="text" value={form.skills} onChange={handleChange('skills')}
                    placeholder="Python, SQL, FastAPI, React" className={inputClass} />
                  <p className="text-[10px] text-slate-300 mt-1">Comma-separated</p>
                </FieldRow>
              </div>
            </div>

            {/* DOCUMENTS */}
            <div>
              <SectionHeader label="Documents" />
              <div className="space-y-4">
                <FieldRow icon={icons.doc}>
                  <label className={labelClass}>Resume</label>
                  <div className="flex items-center gap-3 py-1.5">
                    <label className="cursor-pointer inline-flex items-center gap-2 bg-slate-50 border border-slate-200 hover:border-[#E8503A]/40 text-slate-600 text-sm px-3 py-1.5 rounded-lg transition-colors">
                      {icons.upload}
                      <span className="text-xs">{uploadedFileName || 'Upload PDF / DOCX'}</span>
                      <input type="file" accept=".pdf,.docx" className="hidden" onChange={handleFileChange} />
                    </label>
                    {uploadedFileName && (
                      <button onClick={() => { setPendingFile(null); setUploadedFileName(null) }}
                        className="text-[10px] text-slate-400 hover:text-red-500 transition-colors">
                        Remove
                      </button>
                    )}
                  </div>
                </FieldRow>
                {!uploadedFileName && (
                  <FieldRow icon={<div className="w-5 h-5" />}>
                    <label className={labelClass}>Or file path</label>
                    <input type="text" value={form.resume_path} onChange={handleChange('resume_path')}
                      placeholder="/Users/you/Documents/resume.pdf" className={inputClass} />
                  </FieldRow>
                )}
              </div>
            </div>

            {/* PREFERENCES */}
            <div>
              <SectionHeader label="Preferences" />
              <div className="space-y-4">
                <FieldRow icon={icons.dollar}>
                  <label className={labelClass}>Desired Salary</label>
                  <input type="text" value={form.preferences_json.salary}
                    onChange={e => setForm(p => ({ ...p, preferences_json: { ...p.preferences_json, salary: e.target.value }}))}
                    placeholder="$120k — $150k" className={inputClass} />
                </FieldRow>
                <FieldRow icon={icons.building}>
                  <label className={labelClass}>Work Preference</label>
                  <select value={form.preferences_json.remote_type}
                    onChange={e => setForm(p => ({ ...p, preferences_json: { ...p.preferences_json, remote_type: e.target.value }}))}
                    className={inputClass + " cursor-pointer"}>
                    <option value="remote">Remote</option>
                    <option value="hybrid">Hybrid</option>
                    <option value="onsite">On-site</option>
                  </select>
                </FieldRow>
              </div>
            </div>

            {/* ADDITIONAL CONTEXT */}
            <div>
              <SectionHeader label="Additional Context" />
              <FieldRow icon={icons.sparkle}>
                <label className={labelClass}>Tell the AI anything</label>
                <textarea
                  value={form.additional_info}
                  onChange={handleChange('additional_info')}
                  placeholder="Personal pitch, extra context for open-ended ATS questions, niche skills, career goals..."
                  rows={3}
                  className={inputClass + " resize-none"}
                />
              </FieldRow>
            </div>
          </div>

          {/* ---- Footer / Save ---- */}
          <div className="px-8 py-5 bg-slate-50/50 border-t border-slate-100">
            <button onClick={handleSave} disabled={uploading}
              className="w-full bg-[#E8503A] hover:bg-[#d4442f] active:scale-[0.99] disabled:opacity-50 text-white py-2.5 rounded-xl text-sm font-semibold transition-all shadow-sm">
              {uploading ? 'Uploading...' : 'Save Profile'}
            </button>

            {/* Success */}
            {saved && (
              <div className="flex items-center justify-center gap-2 text-emerald-600 text-sm mt-3 animate-fade-in">
                {icons.check}
                Profile saved successfully.
              </div>
            )}

            {/* Error */}
            {saveError && (
              <div className="flex items-center justify-center gap-2 text-red-500 text-sm mt-3">
                {icons.x}
                {saveError}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
