import { useRef, useState } from 'react'

const apiUrl = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

function ResumeUpload({ onExtracted, disabled }) {
  const [uploading, setUploading] = useState(false)
  const [dragging, setDragging] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const fileInput = useRef(null)

  async function handleFile(file) {
    if (!file) return

    setMessage('')
    setError('')

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Please select a PDF file.')
      return
    }

    if (file.size > 5 * 1024 * 1024) {
      setError('The PDF must be smaller than 5 MB.')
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
        throw new Error('No readable text was extracted from this PDF.')
      }

      onExtracted(data.extracted_text)

      setMessage(
        `${data.filename} · ${data.word_count} words extracted`
      )
    } catch (err) {
      setError(err.message || 'Could not upload your resume.')
    } finally {
      setUploading(false)
    }
  }

  function handleDrop(event) {
    event.preventDefault()
    setDragging(false)

    if (disabled || uploading) return

    handleFile(event.dataTransfer.files?.[0])
  }

  return (
    <div
      className={`upload-dropzone ${dragging ? 'dragging' : ''} ${disabled ? 'upload-disabled' : ''}`}
      onDragOver={(event) => {
        event.preventDefault()
        if (!disabled && !uploading) setDragging(true)
      }}
      onDragLeave={(event) => {
        if (!event.currentTarget.contains(event.relatedTarget)) {
          setDragging(false)
        }
      }}
      onDrop={handleDrop}
    >
      <input
        ref={fileInput}
        className="hidden-file-input"
        type="file"
        accept=".pdf,application/pdf"
        onChange={(event) => {
          handleFile(event.target.files?.[0])
          event.target.value = ''
        }}
        disabled={disabled || uploading}
      />

      <div className="upload-icon">↑</div>

      <div className="upload-copy">
        <strong>
          {uploading ? 'Extracting your resume...' : 'Drop your resume here'}
        </strong>
        <span>PDF format · Maximum file size 5 MB</span>
      </div>

      <button
        type="button"
        className="browse-button"
        onClick={() => fileInput.current?.click()}
        disabled={disabled || uploading}
      >
        {uploading ? 'Please wait...' : 'Browse files'}
      </button>

      {message && (
        <div className="upload-feedback upload-success">
          <span>✓</span>
          {message}
        </div>
      )}

      {error && (
        <div className="upload-feedback upload-error" role="alert">
          <span>!</span>
          {error}
        </div>
      )}
    </div>
  )
}

export default ResumeUpload