import { useState } from 'react'
import { sleepAnalyze, emotionAnalyze, circadianAnalyze, uploadEdf } from '../lib/api'

export default function Analyze() {
  const [sleepSignal, setSleepSignal] = useState('0.1,0.2,0.0,0.3,0.1,0.05,0.2')
  const [emotionWindow, setEmotionWindow] = useState('[[0.1,0.2],[0.0,0.1],[0.2,0.3],[0.1,0.2]]')
  const [circadianTimestamps, setCircadianTimestamps] = useState('2025-11-03T08:00:00,2025-11-03T12:00:00')
  const [circadianActivity, setCircadianActivity] = useState('10,25')
  const [out, setOut] = useState<any>(null)
  const [edfFile, setEdfFile] = useState<File | null>(null)

  return (
    <div>
      <h2>Analyze</h2>
      <div style={{ display:'grid', gap:12, maxWidth:640 }}>
        <section>
          <h3>Sleep</h3>
          <input value={sleepSignal} onChange={e=>setSleepSignal(e.target.value)} style={{ width:'100%' }} />
          <button onClick={async()=>{
            const arr = sleepSignal.split(',').map(v=>Number(v.trim())).filter(v=>!isNaN(v))
            setOut(await sleepAnalyze(arr))
          }}>Run Sleep</button>
        </section>
        <section>
          <h3>Emotion</h3>
          <input value={emotionWindow} onChange={e=>setEmotionWindow(e.target.value)} style={{ width:'100%' }} />
          <button onClick={async()=>{
            const val = JSON.parse(emotionWindow)
            setOut(await emotionAnalyze(val))
          }}>Run Emotion</button>
        </section>
        <section>
          <h3>Circadian</h3>
          <input value={circadianTimestamps} onChange={e=>setCircadianTimestamps(e.target.value)} style={{ width:'100%' }} />
          <input value={circadianActivity} onChange={e=>setCircadianActivity(e.target.value)} style={{ width:'100%' }} />
          <button onClick={async()=>{
            const ts = circadianTimestamps.split(',').map(v=>v.trim())
            const act = circadianActivity.split(',').map(v=>Number(v.trim())).filter(v=>!isNaN(v))
            setOut(await circadianAnalyze(ts, act))
          }}>Run Circadian</button>
        </section>
        <section>
          <h3>Sleep (EDF Upload)</h3>
          <input type="file" accept=".edf" onChange={(e)=> setEdfFile(e.target.files?.[0] || null)} />
          <button disabled={!edfFile} onClick={async()=>{
            if (!edfFile) return
            setOut(await uploadEdf(edfFile))
          }}>Upload & Analyze EDF</button>
        </section>
        {out && <pre>{JSON.stringify(out,null,2)}</pre>}
        {out? <div style={{fontSize: '100px', color:'pink'}}>{out.record_id}</div> : null}
      </div>
    </div>
  )
}


