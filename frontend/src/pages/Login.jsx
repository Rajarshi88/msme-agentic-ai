import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { login } from '../api'

export default function Login() {
  const [email, setEmail] = useState('owner@example.com')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      const data = await login(email, password)
      localStorage.setItem('token', data.access_token)
      navigate('/')
    } catch (err) {
      setError('Invalid email or password')
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50">
      <form onSubmit={handleSubmit} className="bg-white p-8 rounded-xl shadow-sm border w-full max-w-sm">
        <h1 className="text-xl font-semibold text-brand-dark mb-1">Agentic AI for MSMEs</h1>
        <p className="text-sm text-gray-500 mb-6">Owner login</p>

        <label className="block text-sm text-gray-600 mb-1">Email</label>
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="w-full border rounded-md px-3 py-2 mb-4 text-sm"
        />

        <label className="block text-sm text-gray-600 mb-1">Password</label>
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          className="w-full border rounded-md px-3 py-2 mb-4 text-sm"
        />

        {error && <p className="text-sm text-red-500 mb-4">{error}</p>}

        <button type="submit" className="w-full bg-brand text-white rounded-md py-2 text-sm font-medium hover:bg-brand-dark">
          Log in
        </button>

        <p className="text-xs text-gray-400 mt-4">
          Demo credentials come from your backend .env (OWNER_EMAIL / OWNER_PASSWORD).
        </p>
      </form>
    </div>
  )
}
