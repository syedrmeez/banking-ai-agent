'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'
import { ClipboardList } from 'lucide-react'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function AuditPage() {
  const [logs, setLogs] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    axios.get(`${API_BASE}/audit-logs?limit=50`)
      .then(res => setLogs(res.data.logs || []))
      .catch(err => console.error(err))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Audit Logs</h1>
      
      <div className="bg-white rounded-lg shadow">
        <div className="p-6 border-b">
          <h2 className="text-lg font-semibold">Workflow & Audit History</h2>
        </div>
        <div className="p-6">
          {loading ? (
            <p className="text-center py-4">Loading...</p>
          ) : logs.length === 0 ? (
            <p className="text-gray-500 text-center py-4">No audit logs</p>
          ) : (
            logs.map((log: any) => (
              <div key={log.log_id} className="border-b py-3 last:border-0">
                <div className="flex items-start gap-3">
                  <ClipboardList className="text-blue-600 flex-shrink-0 mt-1" size={20} />
                  <div className="flex-1">
                    <div className="flex justify-between">
                      <p className="font-medium">{log.action}</p>
                      <p className="text-sm text-gray-600">{log.timestamp}</p>
                    </div>
                    <p className="text-sm text-gray-700 mt-1">{log.details}</p>
                    {log.customer_id && (
                      <p className="text-xs text-gray-500 mt-1">Customer: {log.customer_id}</p>
                    )}
                    {log.thread_id && (
                      <p className="text-xs text-gray-500">Thread: {log.thread_id.substring(0, 8)}...</p>
                    )}
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
