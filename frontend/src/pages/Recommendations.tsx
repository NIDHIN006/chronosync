import { useState } from 'react'
import { generateRecommendations } from '../lib/api'

export default function Recommendations() {
  const [rec, setRec] = useState<any>(null)
  return (
    <div>
      <h2>Recommendations</h2>
      <button onClick={async()=> setRec(await generateRecommendations())}>Generate</button>
      {rec && <pre>{JSON.stringify(rec, null, 2)}</pre>}
    </div>
  )
}


