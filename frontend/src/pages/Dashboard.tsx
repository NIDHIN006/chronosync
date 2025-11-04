import { useEffect, useState } from 'react'
import { me, progressHistory } from '../lib/api'
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'

export default function Dashboard() {
  const [profile, setProfile] = useState<any>(null)
  const [history, setHistory] = useState<any[]>([])

  useEffect(() => {
    me().then(setProfile).catch(()=>{})
    progressHistory().then(res => setHistory(res.records || [])).catch(()=>{})
  }, [])

  const sleepData = history.filter(r=>r.sleep_score!=null).map(r=>({ date: r.date.slice(0,10), score: r.sleep_score }))

  return (
    <div>
      <h2>Dashboard</h2>
      {profile && <div>Welcome, {profile.full_name || profile.email}</div>}
      <div style={{ height: 240, marginTop: 16, border: '1px solid #ddd' }}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={sleepData}>
            <XAxis dataKey="date"/>
            <YAxis domain={[0,100]} />
            <Tooltip />
            <Line type="monotone" dataKey="score" stroke="#3b82f6" />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div style={{ marginTop: 16 }}>
        <h3>Latest</h3>
        <ul>
          {history.slice(0,5).map((r,i)=> (
            <li key={i}>{r.date.slice(0,19).replace('T',' ')} — Sleep: {r.sleep_score ?? '-'} | Emotion: {r.emotion ?? '-'} | Chronotype: {r.chronotype ?? '-'}</li>
          ))}
        </ul>
      </div>
    </div>
  )
}


