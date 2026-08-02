import { useEffect, useState } from 'react'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import { getProducts, getForecasts } from '../api'

export default function Forecasts() {
  const [products, setProducts] = useState([])
  const [selectedId, setSelectedId] = useState(null)
  const [forecasts, setForecasts] = useState([])

  useEffect(() => {
    getProducts().then((data) => {
      setProducts(data)
      if (data.length) setSelectedId(data[0].id)
    })
  }, [])

  useEffect(() => {
    if (selectedId) {
      getForecasts(selectedId).then(setForecasts)
    }
  }, [selectedId])

  const chartData = forecasts
    .slice()
    .reverse()
    .map((f) => ({
      date: new Date(f.generated_at).toLocaleDateString(),
      confidence: f.confidence,
      daysToDepletion: f.predicted_depletion_date
        ? Math.max(0, Math.round((new Date(f.predicted_depletion_date) - new Date()) / (1000 * 60 * 60 * 24)))
        : null,
    }))

  return (
    <div className="max-w-3xl mx-auto py-8 px-4">
      <h1 className="text-lg font-semibold mb-4">Demand Forecasts</h1>

      <select
        value={selectedId || ''}
        onChange={(e) => setSelectedId(Number(e.target.value))}
        className="border rounded-md px-3 py-2 text-sm mb-6"
      >
        {products.map((p) => (
          <option key={p.id} value={p.id}>
            {p.name} ({p.sku}) — stock: {p.current_stock}
          </option>
        ))}
      </select>

      {chartData.length === 0 ? (
        <p className="text-sm text-gray-400">No forecast history yet for this product — run a forecast from the Alerts page.</p>
      ) : (
        <div className="bg-white border rounded-xl p-4">
          <p className="text-sm text-gray-500 mb-2">Predicted days until stockout, over time</p>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" fontSize={12} />
              <YAxis fontSize={12} />
              <Tooltip />
              <Line type="monotone" dataKey="daysToDepletion" stroke="#0f766e" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}
