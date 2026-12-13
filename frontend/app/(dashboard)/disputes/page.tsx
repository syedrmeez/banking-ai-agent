'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'
import { AlertCircle, CheckCircle, XCircle } from 'lucide-react'
import { useCustomer } from '../customer-context'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function DisputesPage() {
  const { customers, selectedCustomer, setSelectedCustomer } = useCustomer()
  const [disputes, setDisputes] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (selectedCustomer) {
      setLoading(true)
      axios.get(`${API_BASE}/customers/${selectedCustomer}/disputes`)
        .then(res => setDisputes(res.data.disputes || []))
        .catch(err => console.error(err))
        .finally(() => setLoading(false))
    }
  }, [selectedCustomer])

  const getStatusIcon = (status: string) => {
    if (status === 'submitted') return <CheckCircle className="text-green-600" size={20} />
    if (status === 'rejected') return <XCircle className="text-red-600" size={20} />
    return <AlertCircle className="text-yellow-600" size={20} />
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Transaction Disputes</h1>
      
      <div className="mb-6">
        <select 
          value={selectedCustomer}
          onChange={(e) => setSelectedCustomer(e.target.value)}
          className="px-4 py-2 border rounded-lg"
        >
          {customers.map(c => (
            <option key={c.customer_id} value={c.customer_id}>
              {c.first_name} {c.last_name} ({c.customer_id})
            </option>
          ))}
        </select>
      </div>

      <div className="bg-white rounded-lg shadow">
        <div className="p-6 border-b">
          <h2 className="text-lg font-semibold">Dispute History</h2>
          <p className="text-sm text-gray-600">All disputes require human approval (DEMO data)</p>
        </div>
        <div className="p-6">
          {loading ? (
            <p className="text-center py-4">Loading...</p>
          ) : disputes.length === 0 ? (
            <p className="text-gray-500 text-center py-4">No disputes found</p>
          ) : (
            disputes.map((dispute: any) => (
              <div key={dispute.dispute_id} className="border rounded-lg p-4 mb-4 last:mb-0">
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-2">
                    {getStatusIcon(dispute.status)}
                    <h3 className="font-semibold">{dispute.dispute_id}</h3>
                  </div>
                  <span className="px-2 py-1 bg-gray-100 rounded text-sm">{dispute.status}</span>
                </div>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <p><span className="text-gray-600">Transaction:</span> {dispute.transaction_id}</p>
                  <p><span className="text-gray-600">Amount:</span> ${dispute.amount?.toFixed(2)}</p>
                  <p><span className="text-gray-600">Reason:</span> {dispute.reason}</p>
                  <p><span className="text-gray-600">Requested:</span> {dispute.requested_at?.split(' ')[0]}</p>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
