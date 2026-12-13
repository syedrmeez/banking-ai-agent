'use client'

import { createContext, useContext, useEffect, useState } from 'react'
import axios from 'axios'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

type Customer = {
  customer_id: string
  first_name: string
  last_name: string
  email?: string
  phone?: string
}

type CustomerContextValue = {
  customers: Customer[]
  selectedCustomer: string
  setSelectedCustomer: (customerId: string) => void
}

const CustomerContext = createContext<CustomerContextValue | undefined>(undefined)

export function CustomerProvider({ children }: { children: React.ReactNode }) {
  const [customers, setCustomers] = useState<Customer[]>([])
  const [selectedCustomer, setSelectedCustomer] = useState('')

  useEffect(() => {
    axios.get(`${API_BASE}/customers`)
      .then(res => {
        setCustomers(res.data.customers || [])
        if (res.data.customers?.length > 0) {
          setSelectedCustomer(res.data.customers[0].customer_id)
        }
      })
      .catch(err => console.error(err))
  }, [])

  return (
    <CustomerContext.Provider value={{ customers, selectedCustomer, setSelectedCustomer }}>
      {children}
    </CustomerContext.Provider>
  )
}

export function useCustomer() {
  const context = useContext(CustomerContext)
  if (!context) {
    throw new Error('useCustomer must be used within a CustomerProvider')
  }
  return context
}
