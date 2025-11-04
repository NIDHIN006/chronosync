import { useEffect, useState } from 'react'
import { Link, Route, Routes, useNavigate } from 'react-router-dom'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import Analyze from './pages/Analyze'
import Plans from './pages/Plans'
import Recommendations from './pages/Recommendations'

export default function App() {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem('token'))
  const navigate = useNavigate()

  useEffect(() => {
    if (!token) navigate('/login')
  }, [token, navigate])

  return (
    <div style={{ fontFamily: 'system-ui, sans-serif', padding: 16 }}>
      <nav style={{ display: 'flex', gap: 12, marginBottom: 16 }}>
        <Link to="/">Dashboard</Link>
        <Link to="/analyze">Analyze</Link>
        <Link to="/plans">Daily Plan</Link>
        <Link to="/recommendations">Recommendations</Link>
        {!token ? (
          <Link to="/login">Login</Link>
        ) : (
          <button onClick={() => { localStorage.removeItem('token'); setToken(null); navigate('/login') }}>Logout</button>
        )}
      </nav>
      <Routes>
        <Route path="/login" element={<Login onLogin={(t) => { localStorage.setItem('token', t); setToken(t); navigate('/') }} />} />
        <Route path="/" element={<Dashboard />} />
        <Route path="/analyze" element={<Analyze />} />
        <Route path="/plans" element={<Plans />} />
        <Route path="/recommendations" element={<Recommendations />} />
      </Routes>
    </div>
  )
}


