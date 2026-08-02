import { useEffect, useState } from 'react'
import { getAlerts, acknowledgeAlert, runForecast } from '../api'
import AlertCard from '../components/AlertCard'

export default function Dashboard() {
  const [alerts, setAlerts] = useState([])
  const [loading, setLoading] = useState(true)
  const [running, setRunning] = useState(false)

  const load = async () => {
    setLoading(true)
    const data = await getAlerts()
    setAlerts(data)
    setLoading(false)
  }

  useEffect(() => {
    load()
  }, [])

  const handleAcknowledge = async (id) => {
    await acknowledgeAlert(id)
    load()
  }

  const handleRunForecast = async () => {
    setRunning(true)
    await runForecast()
    await load()
    setRunning(false)
  }

  return (
    <div className="max-w-3xl mx-auto py-8 px-4">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-lg font-semibold">Stock Alerts</h1>
        <button
          onClick={handleRunForecast}
          disabled={running}
          className="text-sm bg-brand text-white px-4 py-2 rounded-md hover:bg-brand-dark disabled:opacity-50"
        >
          {running ? 'Running forecast…' : 'Run forecast now'}
        </button>
      </div>

      {loading ? (
        <p className="text-sm text-gray-400">Loading…</p>
      ) : alerts.length === 0 ? (
        <p className="text-sm text-gray-400">No alerts yet — run a forecast to generate some.</p>
      ) : (
        <div className="space-y-3">
          {alerts.map((a) => (
            <AlertCard key={a.id} alert={a} onAcknowledge={handleAcknowledge} />
          ))}
        </div>
      )}
    </div>
  )
}
