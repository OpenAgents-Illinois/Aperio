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
    <div className={`rounded-xl border p-4 ${
      blocked ? 'border-red-800 bg-red-950/30' :
      confidence < 0.75 ? 'border-yellow-800 bg-yellow-950/20' :
      'border-green-900 bg-green-950/10'
    }`}>
      <div className="flex justify-between items-center mb-2">
        <span className="text-sm font-medium text-gray-200 capitalize">{field.replace(/_/g, ' ')}</span>
        <ConfidenceBadge score={confidence} />
      </div>
      <textarea
        className="w-full bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-sm text-white resize-none focus:outline-none focus:border-indigo-500"
        rows={3}
        defaultValue={value}
        onChange={e => onOverride(field, e.target.value)}
        placeholder={blocked ? 'Required \u2014 please fill in' : undefined}
      />
      {blocked && (
        <p className="text-xs text-red-400 mt-1">{'\u26a0'} Confidence too low — your input required before submitting.</p>
      )}
    </div>
  )
}
