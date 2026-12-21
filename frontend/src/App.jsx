import { useState } from 'react'
import ResumeUpload from './ResumeUpload'
import './App.css'
import './Upload.css'

const apiUrl = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

function App() {
  const [resume, setResume] = useState('')
  const [job, setJob] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function analyzeMatch() {
    if (!resume.trim() || !job.trim()) {
      setError('Please enter both resume text and job description.')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch(`${apiUrl}/api/jobs/hybrid-match`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          resume_text: resume,
          job_description: job
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to analyze the match.'
        )
      }

      setResult(data)
    } catch (err) {
      setError(err.message || 'Could not connect to the backend.')
    } finally {
      setLoading(false)
    }
  }

  function loadSample() {
    setResume(
      'I have experience with Python, SQL, FastAPI, and machine learning. I have built REST APIs.'
    )
    setJob(
      'We are looking for a developer with Python, SQL, FastAPI, Docker and machine learning skills.'
    )
    setResult(null)
    setError('')
  }

  function handleExtracted(text) {
    setResume(text)
    setResult(null)
    setError('')
  }

  const metrics = result
    ? [
        { label: 'Semantic similarity', value: result.semantic_percentage },
        { label: 'TF-IDF similarity', value: result.tfidf_percentage },
        { label: 'Skill match', value: result.skill_percentage }
      ]
    : []

  return (
    <div className="app">
      <header className="header">
        <div className="brand">
          <div className="brand-icon">IH</div>
          <div>
            <h1>IntelliHire</h1>
            <p>AI Resume Intelligence</p>
          </div>
        </div>
        <span className="header-tag">Match Analyzer</span>
      </header>

      <main className="container">
        <section className="intro">
          <span className="eyebrow">RESUME INTELLIGENCE</span>
          <h2>Find your job match</h2>
          <p>
            Compare your resume with a job description and discover
            your matching skills and skill gaps.
          </p>
        </section>

        <section className="panel">
          <div className="panel-heading">
            <h3>Match inputs</h3>
            <button
              className="secondary-button"
              onClick={loadSample}
              disabled={loading}
            >
              Load sample
            </button>
          </div>

          <ResumeUpload
            onExtracted={handleExtracted}
            disabled={loading}
          />

          <div className="input-grid">
            <label>
              Resume text
              <textarea
                value={resume}
                onChange={(e) => {
                  setResume(e.target.value)
                  setResult(null)
                }}
                placeholder="Upload a PDF or paste your resume text..."
                disabled={loading}
              />
            </label>

            <label>
              Job description
              <textarea
                value={job}
                onChange={(e) => {
                  setJob(e.target.value)
                  setResult(null)
                }}
                placeholder="Paste the job description here..."
                disabled={loading}
              />
            </label>
          </div>

          {error && <div className="error">{error}</div>}

          <button
            className="primary-button"
            onClick={analyzeMatch}
            disabled={loading}
          >
            {loading ? 'Analyzing...' : 'Analyze Match'}
          </button>
        </section>

        {result && (
          <section className="panel results">
            <h3>Match results</h3>

            <div className="score-card">
              <span>Overall hybrid match</span>
              <strong>{result.hybrid_percentage}%</strong>
            </div>

            <div className="metrics-grid">
              {metrics.map((metric) => (
                <div className="metric" key={metric.label}>
                  <span>{metric.label}</span>
                  <strong>{metric.value}%</strong>
                  <div className="track">
                    <div
                      className="fill"
                      style={{
                        width: `${Math.max(0, Math.min(100, metric.value))}%`
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>

            <div className="skills-grid">
              <div>
                <h4>Matched skills</h4>
                <div className="tags">
                  {(result.skill_gap?.matched_skills || []).map((skill) => (
                    <span className="tag matched" key={skill}>
                      {skill}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <h4>Missing skills</h4>
                <div className="tags">
                  {(result.skill_gap?.missing_skills || []).map((skill) => (
                    <span className="tag missing" key={skill}>
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            </div>

            <div className="recommendations">
              <h4>Recommendations</h4>
              {Array.isArray(result.suggestions) ? (
                <ul>
                  {result.suggestions.map((suggestion, index) => (
                    <li key={index}>
                      {typeof suggestion === 'string'
                        ? suggestion
                        : JSON.stringify(suggestion)}
                    </li>
                  ))}
                </ul>
              ) : (
                <p>{result.suggestions || 'No recommendations available.'}</p>
              )}
            </div>
          </section>
        )}
      </main>
    </div>
  )
}

export default App