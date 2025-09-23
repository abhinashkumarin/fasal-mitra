import { useEffect, useState } from 'react'

function App() {
  const [me, setMe] = useState<any>(null)

  useEffect(() => {
    fetch('/api/auth/me').then(r => r.json()).then(setMe).catch(() => {})
  }, [])

  return (
    <div className="min-h-screen bg-gray-50 text-gray-900">
      {/* Top Nav */}
      <div className="h-14 flex items-center justify-between px-4 bg-white border-b">
        <div className="flex items-center gap-3">
          <div className="font-bold text-green-700">FasalMitra</div>
          <input placeholder="Search" className="px-3 py-1 rounded-md border bg-gray-50" />
        </div>
        <div className="flex items-center gap-3">
          <select className="px-2 py-1 border rounded-md">
            <option value="ml">Malayalam</option>
            <option value="en">English</option>
            <option value="hi">हिन्दी</option>
          </select>
          {me ? (
            <form action="/api/auth/logout" method="post">
              <button className="px-3 py-1 rounded-md bg-red-600 text-white">Logout</button>
            </form>
          ) : (
            <button onClick={() => fetch('/api/auth/dev-login', {method: 'POST'}).then(()=>location.reload())} className="px-3 py-1 rounded-md bg-green-600 text-white">Dev Login</button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-12 gap-4 p-4">
        {/* Sidebar */}
        <div className="col-span-2 bg-white rounded-md border p-3 space-y-2">
          {['Home','Queries','Photo Analysis','Live Chat','Experts','Govt Data Sync','Reports','Settings'].map(item => (
            <div key={item} className="px-2 py-2 hover:bg-gray-100 rounded cursor-pointer">{item}</div>
          ))}
        </div>

        {/* Main 3-column */}
        <div className="col-span-10 grid grid-cols-12 gap-4">
          {/* Left panel */}
          <div className="col-span-3 space-y-4">
            <div className="bg-white border rounded-md p-3 h-48">Field Health Heatmap (placeholder)</div>
            <div className="bg-white border rounded-md p-3">Summary Cards</div>
          </div>

          {/* Middle panel */}
          <div className="col-span-6 space-y-4">
            <div className="bg-white border rounded-md p-3 h-64">Chatbot and Threads</div>
            <div className="bg-white border rounded-md p-3 h-48">Photo Diagnosis</div>
            <div className="bg-white border rounded-md p-3">Structured Follow-ups</div>
          </div>

          {/* Right panel */}
          <div className="col-span-3 space-y-4">
            <div className="bg-white border rounded-md p-3">Experts</div>
            <div className="bg-white border rounded-md p-3">Live Connect</div>
            <div className="bg-white border rounded-md p-3">Government Alerts</div>
          </div>
        </div>
      </div>

      {/* Bottom KPI */}
      <div className="p-4 pt-0">
        <div className="bg-white border rounded-md p-3">KPI: Recent queries, impact graphs, real-time stats</div>
      </div>
    </div>
  )
}

export default App
