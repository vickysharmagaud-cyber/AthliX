import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from 'recharts'

export default function PerformanceRadar({ scores, dark = false }) {
  const data = [
    { metric: 'Footwork', value: scores.footwork ?? 0 }, { metric: 'Bat Swing', value: scores.bat_swing ?? 0 },
    { metric: 'Balance', value: scores.balance ?? 0 }, { metric: 'Timing', value: scores.timing ?? 0 },
    { metric: 'Head Stability', value: scores.head_stability ?? 0 },
  ]
  return (
    <ResponsiveContainer width="100%" height={280}>
      <RadarChart data={data}>
        <PolarGrid stroke={dark ? 'rgba(255,255,255,0.12)' : '#E2E8F0'} />
        <PolarAngleAxis dataKey="metric" tick={{ fontSize: 12, fill: dark ? '#CBD5E1' : '#475569' }} />
        <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10, fill: '#94A3B8' }} />
        <Radar name="Score" dataKey="value" stroke="#F97316" fill="#F97316" fillOpacity={0.35} />
      </RadarChart>
    </ResponsiveContainer>
  )
}
