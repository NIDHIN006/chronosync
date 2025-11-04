import { useState } from 'react'
import { generatePlan } from '../lib/api'

export default function Plans() {
  const [plan, setPlan] = useState<any>(null)
  return (
    <div>
      <h2>Daily Plan</h2>
      <button onClick={async()=> setPlan(await generatePlan())}>Generate Plan</button>
      {plan && <pre>{JSON.stringify(plan, null, 2)}</pre>}
    </div>
  )
}


