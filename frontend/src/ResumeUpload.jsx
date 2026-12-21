import { useState } from 'react'

const apiUrl = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

function ResumeUpload({ onExtracted, disabled }) {
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  async function handleUpload(event) {
    const file = event.target.files?.[0]
    event.target.value = ''

    if (!file) return

    setMessage('')
    setError('')

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Please select a PDF file.')
      return
    }

    const formData = new FormData()
    formData.append('file', file)

    setUploading(true)

    try {
      const response = await fetch(`${apiUrl}/api/resumes/parse`, {
        method: 'POST',
        body: formData
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Resume parsing failed.'
        )
      }

      if (!data.extracted_text?.trim()) {
        throw new Error('No text was extracted from this PDF.')
      }

      onExtracted(data.extracted_text)
      setMessage(`Resume parsed successfully: ${data.filename}`)
    } catch (err) {
      setError(err.message || 'Could not upload the resume.')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="upload-section">
      <label className="upload-label">
        Upload PDF resume
        <input
          type="file"
          accept=".pdf,application/pdf"
          onChange={handleUpload}
          disabled={disabled || uploading}
        />
      </label>

      {uploading && <p>Extracting resume text...</p>}
      {message && <p className="upload-success">{message}</p>}
      {error && <p className="upload-error">{error}</p>}
    </div>
  )
}

export default ResumeUpload