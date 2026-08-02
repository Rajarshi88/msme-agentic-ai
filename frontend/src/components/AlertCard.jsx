export default function AlertCard({ alert, onAcknowledge }) {
  return (
    <div
      className={`p-4 rounded-lg border flex items-start justify-between ${
        alert.acknowledged ? 'bg-gray-50 border-gray-200' : 'bg-amber-50 border-amber-300'
      }`}
    >
      <div>
        <p className="text-sm text-gray-800">{alert.message}</p>
        <p className="text-xs text-gray-400 mt-1">
          {new Date(alert.created_at).toLocaleString()}
        </p>
      </div>
      {!alert.acknowledged && (
        <button
          onClick={() => onAcknowledge(alert.id)}
          className="text-xs bg-brand text-white px-3 py-1.5 rounded-md hover:bg-brand-dark shrink-0 ml-4"
        >
          Acknowledge
        </button>
      )}
    </div>
  )
}
