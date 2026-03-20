import React, { useEffect, useState } from 'react'
import axios from 'axios'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell
} from 'recharts'
import './index.css'

const API_BASE = 'http://localhost:8000/api'

function App() {
  const [metrics, setMetrics] = useState(null)
  const [errors, setErrors] = useState([])
  const [recentData, setRecentData] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [metricsRes, errorsRes, recentRes] = await Promise.all([
          axios.get(`${API_BASE}/metrics`),
          axios.get(`${API_BASE}/errors`),
          axios.get(`${API_BASE}/recent`)
        ])

        setMetrics(metricsRes.data)

        // Transform errors object into array for Recharts
        const errArray = Object.entries(errorsRes.data.error_breakdown).map(([name, count]) => ({
          name, count
        })).sort((a, b) => b.count - a.count)
        setErrors(errArray)

        setRecentData(recentRes.data)
      } catch (err) {
        console.error("Failed to fetch data", err)
      } finally {
        setLoading(false)
      }
    }
    fetchData()
    // Poll every 10 seconds to simulate a live dashboard
    const interval = setInterval(fetchData, 10000)
    return () => clearInterval(interval)
  }, [])

  if (loading) return <div className="loading">Initializing Pipeline Telemetry...</div>

  // Custom colors for the bar chart
  const COLORS = ['#ef4444', '#f97316', '#f59e0b', '#84cc16', '#3b82f6']

  return (
    <div className="dashboard-container">
      <header>
        <h1>Clinical Data QA Dashboard</h1>
        <p>Real-time ETL pipeline monitoring and anomaly detection metrics.</p>
      </header>

      <div className="grid-metrics">
        <div className="card metric-card primary">
          <h3>Records Processed</h3>
          <div className="value">{metrics?.total_processed?.toLocaleString() || 0}</div>
        </div>
        <div className="card metric-card success">
          <h3>Clean Data (Loaded)</h3>
          <div className="value">{metrics?.valid_records?.toLocaleString() || 0}</div>
        </div>
        <div className="card metric-card danger">
          <h3>Flagged Anomalies</h3>
          <div className="value">{metrics?.error_records?.toLocaleString() || 0}</div>
        </div>
        <div className="card metric-card">
          <h3>Pipeline Success Rate</h3>
          <div className="value" style={{ color: metrics?.success_rate_percentage > 90 ? 'var(--success)' : '#f59e0b' }}>
            {metrics?.success_rate_percentage || 0}%
          </div>
        </div>
      </div>

      <div className="grid-main">
        <div className="chart-container">
          <h2>Anomaly Distribution (QC Flag Triggers)</h2>
          <div style={{ width: '100%', height: 350 }}>
            <ResponsiveContainer>
              <BarChart data={errors} layout="vertical" margin={{ top: 5, right: 30, left: 20, bottom: 5 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" horizontal={false} />
                <XAxis type="number" stroke="#94a3b8" />
                <YAxis dataKey="name" type="category" width={150} tick={{ fill: '#94a3b8', fontSize: 12 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: 'var(--bg-dark)', borderColor: 'var(--border-glow)', borderRadius: '8px', color: '#fff' }}
                />
                <Bar dataKey="count" radius={[0, 4, 4, 0]}>
                  {errors.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="table-container">
          <h2>Recent Clean Imports (SQLite)</h2>
          <div style={{ overflowX: 'auto' }}>
            <table>
              <thead>
                <tr>
                  <th>Patient ID</th>
                  <th>Site</th>
                  <th>Visit Date</th>
                  <th>HR / BP</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {recentData.slice(0, 6).map((row, i) => (
                  <tr key={i}>
                    <td>{row.patient_id}</td>
                    <td>{row.site_id}</td>
                    <td>{row.visit_date}</td>
                    <td>{row.heart_rate} / {row.blood_pressure}</td>
                    <td><span className="status-badge">Validated</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
