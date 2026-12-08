import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { formatDate } from '../utils/formatters'

export default function PerformanceTrend({ points }) {
  const data = (points || []).map((p) => ({ date: formatDate(p.date), overall: p.overall }))
  if (!data.length) return <p className="py-10 text-center text-sm text-slate-500">Not enough analyses yet to show a trend.</p>
  return (
    <ResponsiveContainer width="100%" height={240}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
        <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#64748B' }} />
        <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#64748B' }} />
        <Tooltip contentStyle={{ borderRadius: 8, border: '1px solid #E2E8F0' }} />
        <Line type="monotone" dataKey="overall" stroke="#F97316" strokeWidth={2.5} dot={{ r: 3, fill: '#F97316' }} />
      </LineChart>
    </ResponsiveContainer>
  )
}
