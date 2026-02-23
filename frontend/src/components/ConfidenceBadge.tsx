export default function ConfidenceBadge({ score }: { score: number }) {
  const pct = Math.round(score * 100)
  const style = score >= 0.75
    ? 'text-emerald-700 bg-emerald-50'
    : score >= 0.40
    ? 'text-amber-700 bg-amber-50'
    : 'text-red-700 bg-red-50'
  return (
    <span className={`text-xs font-mono font-medium px-2 py-0.5 rounded ${style}`}>
      {pct}%
    </span>
  )
}
