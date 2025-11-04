import { useState } from 'react'
import { login, register } from '../lib/api'

export default function Login({ onLogin }: { onLogin: (token: string) => void }) {
  const [email, setEmail] = useState('test@example.com')
  const [password, setPassword] = useState('Passw0rd!')
  const [mode, setMode] = useState<'login'|'register'>('login')
  const [msg, setMsg] = useState<string>('')

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    try {
      if (mode === 'register') {
        await register(email, password, 'User')
        setMsg('Registered. You can now log in.')
        setMode('login')
        return
      }
      const res = await login(email, password)
      onLogin(res.access_token)
    } catch (err: any) {
      setMsg(err?.response?.data?.detail || 'Error')
    }
  }

  return (
    <form onSubmit={submit} style={{ maxWidth: 360, margin: '48px auto', display: 'grid', gap: 8 }}>
      <h2>{mode === 'login' ? 'Login' : 'Register'}</h2>
      <input placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} />
      <input type="password" placeholder="Password" value={password} onChange={e=>setPassword(e.target.value)} />
      <button type="submit">{mode === 'login' ? 'Login' : 'Register'}</button>
      <button type="button" onClick={()=>setMode(mode==='login'?'register':'login')}>
        Switch to {mode==='login'?'Register':'Login'}
      </button>
      {msg && <div>{msg}</div>}
    </form>
  )
}


