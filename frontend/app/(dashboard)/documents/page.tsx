'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'
import { Upload, FileText, RefreshCw } from 'lucide-react'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<string[]>([])
  const [count, setCount] = useState(0)
  const [uploading, setUploading] = useState(false)
  const [indexing, setIndexing] = useState(false)

  const fetchDocuments = () => {
    axios.get(`${API_BASE}/documents`)
      .then(res => {
        setDocuments(res.data.documents || [])
        setCount(res.data.count || 0)
      })
      .catch(err => console.error(err))
  }

  useEffect(() => {
    fetchDocuments()
  }, [])

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    const formData = new FormData()
    formData.append('file', file)
    try {
      await axios.post(`${API_BASE}/documents/upload`, formData)
      fetchDocuments()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  const handleIndex = async () => {
    setIndexing(true)
    try {
      const res = await axios.post(`${API_BASE}/documents/index`)
      alert(res.data.message)
      fetchDocuments()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Indexing failed')
    } finally {
      setIndexing(false)
    }
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Banking Policy Documents</h1>
      
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">Upload & Index</h2>
        <div className="flex gap-4">
          <label className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg cursor-pointer hover:bg-blue-700">
            <Upload size={20} />
            {uploading ? 'Uploading...' : 'Upload PDF'}
            <input type="file" accept=".pdf" onChange={handleUpload} className="hidden" disabled={uploading} />
          </label>
          <button 
            onClick={handleIndex}
            disabled={indexing}
            className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50"
          >
            <RefreshCw size={20} />
            {indexing ? 'Indexing...' : 'Index Documents'}
          </button>
        </div>
        <p className="text-sm text-gray-600 mt-2">Upload policy PDFs and index them for RAG search.</p>
      </div>

      <div className="bg-white rounded-lg shadow">
        <div className="p-6 border-b">
          <h2 className="text-lg font-semibold">Indexed Documents</h2>
          <p className="text-sm text-gray-600">Total chunks in vector store: {count}</p>
        </div>
        <div className="p-6">
          {documents.length === 0 ? (
            <p className="text-gray-500 text-center py-4">No documents found</p>
          ) : (
            documents.map((doc, idx) => (
              <div key={idx} className="flex items-center gap-3 py-2 border-b last:border-0">
                <FileText className="text-blue-600" size={20} />
                <span>{doc}</span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  )
}
