import { useEffect, useState } from 'react'
import api from '../../services/api'
import LoadingSpinner from '../../components/LoadingSpinner'

export default function Users() {
  const [users, setUsers] = useState(null)
  useEffect(() => { api.get('/admin/users').then((r) => setUsers(r.data)) }, [])
  if (!users) return <LoadingSpinner label="Loading users…" />
  return (
    <div>
      <h1 className="mb-4 text-2xl font-bold text-slate-900">Users</h1>
      <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-slate-200 bg-slate-50 text-xs text-slate-500"><tr>{['Name', 'Email', 'Role', 'Active'].map((h) => <th key={h} className="px-4 py-3 font-semibold">{h}</th>)}</tr></thead>
          <tbody>{users.map((u) => (
            <tr key={u.id} className="border-t border-slate-100"><td className="px-4 py-3 font-medium text-slate-900">{u.name}</td><td className="px-4 py-3 text-slate-600">{u.email}</td><td className="px-4 py-3 text-slate-600">{u.role}</td><td className="px-4 py-3 text-slate-600">{u.is_active ? 'Yes' : 'No'}</td></tr>))}</tbody>
        </table>
      </div>
    </div>
  )
}
