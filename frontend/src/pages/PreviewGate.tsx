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

  if (!app) return <div className="text-gray-400">Loading...</div>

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
    navigate('/')
  }

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold mb-2">Review & Approve</h1>
      <p className="text-gray-400 text-sm mb-6">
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
          className="flex-1 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 text-white py-3 rounded-xl font-medium">
          {submitting ? 'Submitting...' : 'Approve & Submit'}
        </button>
        <button
          onClick={() => navigate('/')}
          className="px-6 bg-gray-800 hover:bg-gray-700 text-gray-300 rounded-xl">
          Cancel
        </button>
      </div>

      {blocked && (
        <p className="text-red-400 text-sm mt-3 text-center">
          Fill in all red fields before submitting.
        </p>
      )}
    </div>
  )
}
