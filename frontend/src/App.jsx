import { Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import ProtectedRoute from './components/ProtectedRoute'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import Forecasts from './pages/Forecasts'
import Reengagement from './pages/Reengagement'

export default function App() {
  return (
    <div>
      <Navbar />
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/forecasts"
          element={
            <ProtectedRoute>
              <Forecasts />
            </ProtectedRoute>
          }
        />
        <Route
          path="/reengagement"
          element={
            <ProtectedRoute>
              <Reengagement />
            </ProtectedRoute>
          }
        />
      </Routes>
    </div>
  )
}
