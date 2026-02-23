import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { applicationsApi, pipelineApi } from '../api'
import FieldReviewCard from '../components/FieldReviewCard'

const BLOCK_THRESHOLD = 0.40

export default function PreviewGate() {
  const { appId } = useParams<{ appId: string }>()
  const navigate = useNavigate()
  const [app, setApp] = useState<any>(null)
  const [overrides, setOverrides] = useState<Record<string, string>>({})
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    applicationsApi.get(Number(appId)).then(setApp)
  }, [appId])

  if (!app) return <div className="text-slate-400 text-sm">Loading...</div>

  const pkg = app.submission_package_json ?? {}
  const scores = app.confidence_report_json ?? {}

  const allFields = [
    { key: 'resume_tailored', value: pkg.resume ?? '', score: scores.resume_tailored ?? 1 },
    { key: 'cover_letter', value: pkg.cover_letter ?? '', score: scores.cover_letter ?? 1 },
    ...Object.entries(pkg.ats_answers ?? {}).map(([k, v]) => ({
      key: k, value: String(v), score: scores[k] ?? 0.5,
    })),
  ]

  const blocked = allFields.some(f => f.score < BLOCK_THRESHOLD && !overrides[f.key])

  const handleOverride = (field: string, value: string) => {
    setOverrides(prev => ({ ...prev, [field]: value }))
  }

  const handleApprove = async () => {
    setSubmitting(true)
    await pipelineApi.approve(Number(appId), overrides)
    navigate('/dashboard')
  }

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold text-slate-900 mb-1" style={{ fontFamily: "'Syne', sans-serif" }}>
        Review & Approve
      </h1>
      <p className="text-sm text-slate-500 mb-6">
        Review what Aperio will submit. Edit any field before approving.
      </p>

      <div className="space-y-4">
        {allFields.map(f => (
          <FieldReviewCard
            key={f.key}
            field={f.key}
            value={overrides[f.key] ?? f.value}
            confidence={f.score}
            onOverride={handleOverride}
          />
        ))}
      </div>

      <div className="mt-6 flex gap-3">
        <button
          onClick={handleApprove}
          disabled={blocked || submitting}
          className="flex-1 bg-[#E8503A] hover:bg-[#d4442f] disabled:opacity-40 text-white py-3 rounded-xl font-medium text-sm shadow-sm transition-colors">
          {submitting ? 'Submitting...' : 'Approve & Submit'}
        </button>
        <button
          onClick={() => navigate('/dashboard')}
          className="px-6 bg-slate-100 hover:bg-slate-200 text-slate-600 rounded-xl text-sm font-medium transition-colors">
          Cancel
        </button>
      </div>

      {blocked && (
        <div className="mt-3 flex items-center gap-2 text-red-600 text-sm justify-center">
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z" />
          </svg>
          Fill in all red fields before submitting.
        </div>
      )}
    </div>
  )
}
