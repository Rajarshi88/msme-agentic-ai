import { Link, useNavigate, useLocation } from 'react-router-dom'

export default function Navbar() {
  const navigate = useNavigate()
  const location = useLocation()

  const logout = () => {
    localStorage.removeItem('token')
    navigate('/login')
  }

  const linkClass = (path) =>
    `px-3 py-2 rounded-md text-sm font-medium ${
      location.pathname === path ? 'bg-brand text-white' : 'text-gray-600 hover:bg-gray-100'
    }`

  if (location.pathname === '/login') return null

  return (
    <nav className="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between">
      <div className="font-semibold text-brand-dark">Agentic AI · MSME Dashboard</div>
      <div className="flex gap-2">
        <Link to="/" className={linkClass('/')}>Alerts</Link>
        <Link to="/forecasts" className={linkClass('/forecasts')}>Forecasts</Link>
        <Link to="/reengagement" className={linkClass('/reengagement')}>Re-engagement</Link>
      </div>
      <button onClick={logout} className="text-sm text-gray-500 hover:text-gray-800">Log out</button>
    </nav>
  )
}
