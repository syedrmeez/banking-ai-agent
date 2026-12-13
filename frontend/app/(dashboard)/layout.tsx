'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { 
  LayoutDashboard, 
  MessageSquare, 
  FileText, 
  AlertCircle, 
  ClipboardList
} from 'lucide-react'
import { CustomerProvider, useCustomer } from './customer-context'

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <CustomerProvider>
      <DashboardShell>{children}</DashboardShell>
    </CustomerProvider>
  )
}

function DashboardShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname()
  const { customers, selectedCustomer, setSelectedCustomer } = useCustomer()

  const navItems = [
    { href: '/', label: 'Dashboard', icon: LayoutDashboard },
    { href: '/assistant', label: 'AI Assistant', icon: MessageSquare },
    { href: '/documents', label: 'Banking Documents', icon: FileText },
    { href: '/disputes', label: 'Disputes', icon: AlertCircle },
    { href: '/audit', label: 'Audit Logs', icon: ClipboardList },
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="flex">
        {/* Sidebar */}
        <aside className="w-64 bg-blue-900 text-white min-h-screen fixed">
          <div className="p-6">
            <h1 className="text-xl font-bold">🏦 Banking AI Agent</h1>
            <p className="text-xs text-blue-200 mt-1">DEMO - FICTIONAL DATA</p>
          </div>
          
          <div className="px-4 mb-6">
            <label className="text-xs text-blue-200 block mb-2">Select Customer</label>
            <select 
              value={selectedCustomer}
              onChange={(e) => setSelectedCustomer(e.target.value)}
              className="w-full p-2 rounded bg-blue-800 text-white text-sm"
            >
              {customers.map(c => (
                <option key={c.customer_id} value={c.customer_id}>
                  {c.first_name} {c.last_name} ({c.customer_id})
                </option>
              ))}
            </select>
            <p className="text-xs text-blue-300 mt-1">Not real authentication</p>
          </div>

          <nav className="px-4 space-y-2">
            {navItems.map(item => {
              const Icon = item.icon
              const isActive = pathname === item.href
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-3 px-4 py-2 rounded-lg transition-colors ${
                    isActive 
                      ? 'bg-blue-700 text-white' 
                      : 'text-blue-100 hover:bg-blue-800'
                  }`}
                >
                  <Icon size={20} />
                  <span>{item.label}</span>
                </Link>
              )
            })}
          </nav>

          <div className="absolute bottom-4 left-4 right-4 text-xs text-blue-300">
            <p>⚠️ Not a real banking service</p>
          </div>
        </aside>

        {/* Main content */}
        <main className="ml-64 flex-1 p-8">
          <div className="mb-6">
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3">
              <p className="text-sm text-yellow-800 font-semibold">
                ⚠️ DEMO — FICTIONAL BANKING DATA ONLY
              </p>
            </div>
          </div>
          {children}
        </main>
      </div>
    </div>
  )
}
