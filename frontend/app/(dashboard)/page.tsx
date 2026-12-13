'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'
import { Wallet, CreditCard, TrendingUp } from 'lucide-react'
import { useCustomer } from './customer-context'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function DashboardPage() {
  const { selectedCustomer } = useCustomer()
  const [summary, setSummary] = useState<any>(null)
  const [transactions, setTransactions] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (selectedCustomer) {
      setLoading(true)
      Promise.all([
        axios.get(`${API_BASE}/customers/${selectedCustomer}/summary`),
        axios.get(`${API_BASE}/customers/${selectedCustomer}/transactions?limit=5`)
      ])
        .then(([sumRes, txRes]) => {
          setSummary(sumRes.data)
          setTransactions(txRes.data.transactions || [])
        })
        .catch(err => console.error(err))
        .finally(() => setLoading(false))
    }
  }, [selectedCustomer])

  if (loading) {
    return <div className="text-center py-8">Loading...</div>
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Dashboard</h1>
      
      {summary && (
        <>
          <div className="mb-6">
            <h2 className="text-xl font-semibold text-gray-800">
              Welcome, {summary.customer.first_name} {summary.customer.last_name}
            </h2>
            <p className="text-gray-600">Customer ID: {summary.customer.customer_id}</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Total Balance</p>
                  <p className="text-2xl font-bold text-gray-900">
                    ${summary.summary.total_balance?.toFixed(2)} USD
                  </p>
                </div>
                <Wallet className="text-blue-600" size={32} />
              </div>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Accounts</p>
                  <p className="text-2xl font-bold text-gray-900">
                    {summary.summary.account_count}
                  </p>
                </div>
                <CreditCard className="text-green-600" size={32} />
              </div>
            </div>

            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">Status</p>
                  <p className="text-lg font-semibold text-green-600">Active</p>
                </div>
                <TrendingUp className="text-purple-600" size={32} />
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow mb-6">
            <div className="p-6 border-b">
              <h3 className="text-lg font-semibold">Accounts</h3>
            </div>
            <div className="p-6">
              {summary.summary.accounts?.map((acc: any) => (
                <div key={acc.account_id} className="flex justify-between py-3 border-b last:border-0">
                  <div>
                    <p className="font-medium">{acc.account_type}</p>
                    <p className="text-sm text-gray-600">{acc.account_id}</p>
                  </div>
                  <div className="text-right">
                    <p className="font-semibold">${acc.balance?.toFixed(2)} {acc.currency}</p>
                    <p className="text-sm text-gray-600">{acc.status}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-lg shadow">
            <div className="p-6 border-b">
              <h3 className="text-lg font-semibold">Recent Transactions</h3>
            </div>
            <div className="p-6">
              {transactions.length === 0 ? (
                <p className="text-gray-500 text-center py-4">No transactions</p>
              ) : (
                transactions.map((tx: any) => (
                  <div key={tx.transaction_id} className="flex justify-between py-3 border-b last:border-0">
                    <div>
                      <p className="font-medium">{tx.description}</p>
                      <p className="text-sm text-gray-600">{tx.merchant} • {tx.transaction_id}</p>
                    </div>
                    <div className="text-right">
                      <p className={`font-semibold ${tx.transaction_type === 'credit' ? 'text-green-600' : 'text-red-600'}`}>
                        {tx.transaction_type === 'credit' ? '+' : '-'}${tx.amount?.toFixed(2)}
                      </p>
                      <p className="text-sm text-gray-600">{tx.transaction_date?.split(' ')[0]}</p>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </>
      )}
    </div>
  )
}
