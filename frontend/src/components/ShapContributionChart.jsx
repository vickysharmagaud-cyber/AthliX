import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts'

export default function ShapContributionChart({ positive = [], negative = [], dark = false }) {
  const data = [...positive.map((p) => ({ name: p.feature, value: p.shap_value })), ...negative.map((n) => ({ name: n.feature, value: n.shap_value }))]
    .sort((a, b) => b.value - a.value)
  if (!data.length) return <p className="text-sm text-slate-500">No SHAP explanation available for this analysis yet.</p>
  const tick = { fontSize: 11, fill: dark ? '#94A3B8' : '#64748B' }
  return (
    <div>
      <ResponsiveContainer width="100%" height={Math.max(180, data.length * 32)}>
        <BarChart data={data} layout="vertical" margin={{ left: 40 }}>
          <CartesianGrid strokeDasharray="3 3" stroke={dark ? 'rgba(255,255,255,0.08)' : '#E2E8F0'} />
          <XAxis type="number" tick={tick} />
          <YAxis type="category" dataKey="name" width={130} tick={tick} />
          <Tooltip formatter={(v) => v.toFixed(3)} contentStyle={{ background: dark ? '#111832' : '#fff', border: '1px solid rgba(148,163,184,0.3)', borderRadius: 8 }} />
          <Bar dataKey="value">{data.map((d, i) => <Cell key={i} fill={d.value >= 0 ? '#22C55E' : '#EF4444'} />)}</Bar>
        </BarChart>
      </ResponsiveContainer>
      <p className="mt-2 text-xs text-slate-500">Bars show how much each feature contributed to this model's prediction — not proof that a factor caused the result (SHAP explains the model, not causality).</p>
    </div>
  )
}
