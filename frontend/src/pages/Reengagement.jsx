import { useEffect, useState } from 'react'
import { getProducts, getReengagementEvents, previewCustomers, triggerReengagement } from '../api'

export default function Reengagement() {
  const [products, setProducts] = useState([])
  const [selectedId, setSelectedId] = useState(null)
  const [preview, setPreview] = useState([])
  const [events, setEvents] = useState([])
  const [sending, setSending] = useState(false)

  const loadEvents = () => getReengagementEvents().then(setEvents)

  useEffect(() => {
    getProducts().then((data) => {
      setProducts(data)
      if (data.length) setSelectedId(data[0].id)
    })
    loadEvents()
  }, [])

  useEffect(() => {
    if (selectedId) previewCustomers(selectedId).then(setPreview)
  }, [selectedId])

  const handleSend = async () => {
    setSending(true)
    await triggerReengagement(selectedId)
    await loadEvents()
    setSending(false)
  }

  return (
    <div className="max-w-3xl mx-auto py-8 px-4 space-y-8">
      <div>
        <h1 className="text-lg font-semibold mb-4">Trigger Re-engagement</h1>
        <select
          value={selectedId || ''}
          onChange={(e) => setSelectedId(Number(e.target.value))}
          className="border rounded-md px-3 py-2 text-sm mb-4"
        >
          {products.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name} ({p.sku})
            </option>
          ))}
        </select>

        <div className="bg-white border rounded-xl p-4">
          <p className="text-sm text-gray-500 mb-3">
            {preview.length} matched customer{preview.length !== 1 ? 's' : ''} will be messaged:
          </p>
          <ul className="text-sm text-gray-700 space-y-1 mb-4">
            {preview.map((c) => (
              <li key={c.id}>• {c.name} — {c.phone_number}</li>
            ))}
            {preview.length === 0 && <li className="text-gray-400">No past buyers found for this product.</li>}
          </ul>
          <button
            onClick={handleSend}
            disabled={sending || preview.length === 0}
            className="text-sm bg-brand text-white px-4 py-2 rounded-md hover:bg-brand-dark disabled:opacity-50"
          >
            {sending ? 'Sending…' : 'Preview & Send'}
          </button>
        </div>
      </div>

      <div>
        <h2 className="text-md font-semibold mb-3">Message Log</h2>
        <div className="bg-white border rounded-xl divide-y">
          {events.length === 0 && <p className="p-4 text-sm text-gray-400">No messages sent yet.</p>}
          {events.map((e) => (
            <div key={e.id} className="p-3 text-sm flex justify-between items-center">
              <span>Product #{e.product_id} → Customer #{e.customer_id}</span>
              <span className="text-xs px-2 py-1 rounded-full bg-emerald-50 text-emerald-700">{e.status}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
