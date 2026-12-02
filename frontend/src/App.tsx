import { useEffect, useState } from 'react'
import { Activity, CircleAlert, Network, RefreshCw, Server, Wifi, WifiOff } from 'lucide-react'
import './App.css'

type Device = {
  device_id: string
  name: string
  device_type: string
  ip_address: string
  status: 'online' | 'offline'
}

type LoadState = 'loading' | 'ready' | 'error'

function App() {
  const [devices, setDevices] = useState<Device[]>([])
  const [state, setState] = useState<LoadState>('loading')
  const [revision, setRevision] = useState(0)

  useEffect(() => {
    const controller = new AbortController()
    fetch('/devices', { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error('Unable to load devices')
        return response.json() as Promise<Device[]>
      })
      .then((data) => {
        setDevices(data)
        setState('ready')
      })
      .catch(() => {
        if (!controller.signal.aborted) setState('error')
      })
    return () => controller.abort()
  }, [revision])

  const online = devices.filter((device) => device.status === 'online').length
  const offline = devices.filter((device) => device.status === 'offline').length
  const refresh = () => {
    setState('loading')
    setRevision((value) => value + 1)
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand"><span className="brand-mark"><Activity size={21} strokeWidth={2.5} /></span><span>NetPulse</span></div>
        <div className="topbar-label"><span className="live-dot" /> NETWORK INVENTORY</div>
      </header>
      <main className="workspace">
        <div className="page-heading">
          <div><p className="eyebrow">NETWORK OPERATIONS <span>/</span> OVERVIEW</p><h1>Device inventory</h1><p className="subtitle">A clear view of your network, all in one place.</p></div>
          <button className="refresh-button" type="button" onClick={refresh} disabled={state === 'loading'} title="Refresh inventory"><RefreshCw size={16} /> Refresh</button>
        </div>
        <section className="summary" aria-label="Device summary">
          <article className="metric"><div className="metric-heading"><span>Total Devices</span><span className="metric-icon total"><Network size={18} /></span></div><strong>{state === 'ready' ? devices.length : '—'}</strong><p>Devices in inventory</p></article>
          <article className="metric"><div className="metric-heading"><span>Online Devices</span><span className="metric-icon online"><Wifi size={18} /></span></div><strong>{state === 'ready' ? online : '—'}</strong><p><span className="status-dot online-dot" /> Currently online</p></article>
          <article className="metric"><div className="metric-heading"><span>Offline Devices</span><span className="metric-icon offline"><WifiOff size={18} /></span></div><strong>{state === 'ready' ? offline : '—'}</strong><p><span className="status-dot offline-dot" /> Currently offline</p></article>
        </section>
        <section className="inventory" aria-labelledby="inventory-heading">
          <div className="inventory-heading"><div><p className="eyebrow">YOUR NETWORK</p><h2 id="inventory-heading">All devices <span className="count">{state === 'ready' ? devices.length : '—'}</span></h2></div><Server size={20} className="inventory-icon" /></div>
          {state === 'loading' && <div className="state" role="status">Loading devices...</div>}
          {state === 'error' && <div className="state error" role="alert"><CircleAlert size={20} /><span>Unable to load devices. Check that the API is running, then refresh.</span></div>}
          {state === 'ready' && devices.length === 0 && <div className="state">No devices in your inventory yet.</div>}
          {state === 'ready' && devices.length > 0 && (
            <div className="table-scroll"><table><thead><tr><th scope="col">DEVICE NAME</th><th scope="col">TYPE</th><th scope="col">IP ADDRESS</th><th scope="col">STATUS</th><th scope="col">DEVICE ID</th></tr></thead>
              <tbody>{devices.map((device) => <tr key={device.device_id}><td><div className="device-name"><span className="device-icon"><Server size={16} /></span>{device.name}</div></td><td className="type">{device.device_type}</td><td className="mono">{device.ip_address}</td><td><span className={`status ${device.status}`}><span className={`status-dot ${device.status}-dot`} />{device.status}</span></td><td className="mono device-id">{device.device_id}</td></tr>)}</tbody>
            </table></div>
          )}
          <div className="inventory-footer"><span>NETPULSE / INVENTORY</span><span>{state === 'ready' ? `${devices.length} devices` : 'NETWORK OVERVIEW'}</span></div>
        </section>
        <footer className="page-footer">NetPulse <span> / </span> Network operations dashboard</footer>
      </main>
    </div>
  )
}

export default App