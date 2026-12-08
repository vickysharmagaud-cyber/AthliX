import { useEffect, useState } from 'react'
import { playerService } from '../../services/playerService'
import { useAuth } from '../../hooks/useAuth'
import LoadingSpinner from '../../components/LoadingSpinner'
import Button from '../../components/Button'

export default function Profile() {
  const { user } = useAuth()
  const [form, setForm] = useState(null)
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)
  useEffect(() => { playerService.getMe().then(setForm) }, [])
  if (!form) return <LoadingSpinner label="Loading profile…" />
  const update = (k, v) => setForm((f) => ({ ...f, [k]: v }))
  const inputCls = 'w-full rounded-lg border border-slate-200 bg-white px-3 py-2.5 text-sm text-slate-800 placeholder:text-slate-400 focus:border-brand-500 focus:outline-none focus:ring-2 focus:ring-brand-500/20'
  const save = async (e) => {
    e.preventDefault(); setSaving(true); setSaved(false)
    try {
      await playerService.updateMe({ age: form.age ? Number(form.age) : null, city: form.city, batting_style: form.batting_style, bowling_style: form.bowling_style, primary_role: form.primary_role, bio: form.bio })
      setSaved(true)
    } finally { setSaving(false) }
  }
  return (
    <div className="mx-auto max-w-xl">
      <h1 className="mb-4 text-2xl font-bold text-slate-900">Profile & Settings</h1>
      <div className="mb-4 rounded-2xl border border-slate-200 bg-white p-4 text-sm text-slate-500 shadow-sm">{user.name} • {user.email}</div>
      <form onSubmit={save} className="space-y-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="grid grid-cols-2 gap-4">
          {[['Age', 'age', 'number'], ['City', 'city'], ['Batting Style', 'batting_style'], ['Primary Role', 'primary_role']].map(([label, key, type]) => (
            <div key={key}><label className="mb-1 block text-xs font-medium text-slate-500">{label}</label><input type={type || 'text'} className={inputCls} value={form[key] || ''} onChange={(e) => update(key, e.target.value)} /></div>
          ))}
        </div>
        <div><label className="mb-1 block text-xs font-medium text-slate-500">Bio</label><textarea className={inputCls} rows={3} value={form.bio || ''} onChange={(e) => update('bio', e.target.value)} /></div>
        {saved && <p className="text-sm text-pitch-600">Profile updated.</p>}
        <Button type="submit" disabled={saving}>{saving ? 'Saving…' : 'Save Changes'}</Button>
      </form>
    </div>
  )
}
