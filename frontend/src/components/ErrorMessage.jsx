export default function ErrorMessage({ message }) {
  if (!message) return null
  return <div className="rounded-lg border border-cherry-500/30 bg-cherry-50 px-4 py-3 text-sm text-cherry-600 dark:bg-cherry-500/10 dark:text-cherry-400">{message}</div>
}
