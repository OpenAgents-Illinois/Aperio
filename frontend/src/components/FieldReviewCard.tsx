import ConfidenceBadge from './ConfidenceBadge'

interface Props {
  field: string
  value: string
  confidence: number
  onOverride: (field: string, value: string) => void
}

export default function FieldReviewCard({ field, value, confidence, onOverride }: Props) {
  const blocked = confidence < 0.40
  return (
    <div className={`rounded-xl border p-4 transition-colors ${
      blocked ? 'border-red-200 bg-red-50/50' :
      confidence < 0.75 ? 'border-amber-200 bg-amber-50/30' :
      'border-emerald-200 bg-emerald-50/30'
    }`}>
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium text-slate-700 capitalize">{field.replace(/_/g, ' ')}</span>
        <ConfidenceBadge score={confidence} />
      </div>
      <textarea
        className="w-full bg-white border border-slate-200 rounded-lg px-3 py-2 text-sm text-slate-900 resize-none focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-400 transition-colors"
        rows={3}
        defaultValue={value}
        onChange={e => onOverride(field, e.target.value)}
        placeholder={blocked ? 'Required \u2014 please fill in' : undefined}
      />
      {blocked && (
        <p className="text-xs text-red-600 mt-1.5 flex items-center gap-1">
          <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z" />
          </svg>
          Confidence too low — your input required before submitting.
        </p>
      )}
    </div>
  )
}
