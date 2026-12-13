'use client'

import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { Send, Bot, User } from 'lucide-react'
import { useCustomer } from '../customer-context'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function AssistantPage() {
  const { customers, selectedCustomer, setSelectedCustomer } = useCustomer()
  const [messages, setMessages] = useState<any[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [threadId, setThreadId] = useState('')
  const [pendingApproval, setPendingApproval] = useState<any>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const sendMessage = async () => {
    if (!input.trim() || !selectedCustomer) return

    const userMsg = { role: 'user', content: input }
    setMessages(prev => [...prev, userMsg])
    setInput('')
    setLoading(true)

    try {
      const res = await axios.post(`${API_BASE}/chat`, {
        question: input,
        customer_id: selectedCustomer,
        thread_id: threadId || undefined
      })
      
      if (res.data.thread_id) setThreadId(res.data.thread_id)
      
      if (res.data.status === 'pending_approval') {
        setPendingApproval({
          threadId: res.data.thread_id,
          interrupt: res.data.interrupt
        })
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: res.data.message || 'Dispute request prepared for human review.'
        }])
      } else {
        setMessages(prev => [...prev, {
          role: 'assistant',
          content: res.data.response,
          sources: res.data.sources
        }])
      }
    } catch (err: any) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Error: ${err.response?.data?.detail || err.message}`
      }])
    } finally {
      setLoading(false)
    }
  }

  const handleApproval = async (action: string, editedReason?: string) => {
    if (!pendingApproval) return
    setLoading(true)
    try {
      const res = await axios.post(`${API_BASE}/disputes/resolve`, {
        thread_id: pendingApproval.threadId,
        action,
        edited_reason: editedReason
      })
      setPendingApproval(null)
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: res.data.response || 'Dispute processed.'
      }])
    } catch (err: any) {
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Error: ${err.response?.data?.detail || err.message}`
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">AI Banking Assistant</h1>
      
      <div className="bg-white rounded-lg shadow h-[600px] flex flex-col">
        <div className="p-4 border-b">
          <select 
            value={selectedCustomer}
            onChange={(e) => setSelectedCustomer(e.target.value)}
            className="px-3 py-2 border rounded-lg"
          >
            {customers.map(c => (
              <option key={c.customer_id} value={c.customer_id}>
                {c.first_name} {c.last_name} ({c.customer_id})
              </option>
            ))}
          </select>
        </div>

        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center text-gray-500 mt-8">
              <Bot size={48} className="mx-auto mb-4" />
              <p>Ask me about banking policies, accounts, transactions, or dispute a transaction.</p>
            </div>
          )}
          {messages.map((msg, idx) => (
            <div key={idx} className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              {msg.role === 'assistant' && <Bot className="text-blue-600 flex-shrink-0" size={24} />}
              <div className={`max-w-[70%] rounded-lg p-3 ${
                msg.role === 'user' 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-gray-100 text-gray-900'
              }`}>
                <p className="whitespace-pre-wrap">{msg.content}</p>
                {msg.sources && msg.sources.length > 0 && (
                  <div className="mt-2 pt-2 border-t border-gray-300">
                    <p className="text-xs font-semibold">Sources:</p>
                    {msg.sources.map((s: any, i: number) => (
                      <p key={i} className="text-xs">- {s[0]}, Page {s[1]}</p>
                    ))}
                  </div>
                )}
              </div>
              {msg.role === 'user' && <User className="text-gray-600 flex-shrink-0" size={24} />}
            </div>
          ))}
          {loading && (
            <div className="flex gap-3">
              <Bot className="text-blue-600" size={24} />
              <div className="bg-gray-100 rounded-lg p-3">
                <p className="text-gray-600">Thinking...</p>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {pendingApproval && (
          <div className="p-4 bg-yellow-50 border-t border-yellow-200">
            <p className="font-semibold text-yellow-900 mb-2">⏸️ Pending Approval Required</p>
            <div className="text-sm text-yellow-800 mb-3">
              <pre className="bg-white p-2 rounded overflow-x-auto">
                {JSON.stringify(pendingApproval.interrupt?.proposed_dispute, null, 2)}
              </pre>
            </div>
            <div className="flex gap-2">
              <button 
                onClick={() => handleApproval('approve')}
                className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
                disabled={loading}
              >
                Approve
              </button>
              <button 
                onClick={() => handleApproval('reject')}
                className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
                disabled={loading}
              >
                Reject
              </button>
            </div>
          </div>
        )}

        <div className="p-4 border-t flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
            placeholder="Ask a question or dispute a transaction (e.g., dispute TX1002)..."
            className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            disabled={loading || !!pendingApproval}
          />
          <button 
            onClick={sendMessage}
            disabled={loading || !!pendingApproval || !input.trim()}
            className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
          >
            <Send size={20} />
          </button>
        </div>
      </div>
    </div>
  )
}
