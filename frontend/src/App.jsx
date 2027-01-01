import { useEffect, useState } from 'react'
import { fetchHealth } from './api/health'
import './App.css'

function App() {
  const [health, setHealth] = useState({ status: 'checking', detail: '' })

  useEffect(() => {
    fetchHealth()
      .then((result) => setHealth({ status: 'ok', detail: result.status }))
      .catch((error) =>
        setHealth({
          status: 'error',
          detail: error instanceof Error ? error.message : 'Backend unavailable',
        }),
      )
  }, [])

  return (
    <main className="foundation">
      <section>
        <p className="eyebrow">Support Ticket AI</p>
        <h1>Foundation ready</h1>
        <div className={`health health-${health.status}`} role="status">
          <span>Backend: {health.status}</span>
          {health.detail ? <small>{health.detail}</small> : null}
        </div>
      </section>
    </main>
  )
}

export default App
