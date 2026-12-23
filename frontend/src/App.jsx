
import { useMemo, useState } from 'react'
import ResumeUpload from './ResumeUpload'
import './App.css'
import './Upload.css'
import './Experience.css'

const apiUrl = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

function MetricCard({ label, value, description }) {
  const percentage = Math.max(0, Math.min(100, Number(value) || 0))

  return (
    <article className="metric-card">
      <div className="metric-top">
        <span>{label}</span>
        <span className="metric-indicator">●</span>
      </div>
      <strong>{percentage.toFixed(1)}%</strong>
      <div className="progress-track">
        <div className="progress-fill" style={{ width: `${percentage}%` }} />
      </div>
      <p>{description}</p>
    </article>
  )
}

function SkillList({ title, skills, type, emptyMessage }) {
  return (
    <section className="skill-card">
      <div className="skill-heading">
        <h3>{title}</h3>
        <span>{skills.length}</span>
      </div>

      {skills.length ? (
        <div className="skill-tags">
          {skills.map((skill) => (
            <span className={`skill-tag ${type}`} key={skill}>
              {skill}
            </span>
          ))}
        </div>
      ) : (
        <p className="empty-message">{emptyMessage}</p>
      )}
    </section>
  )
}

function ExperienceMetric({ label, value, detail }) {
  const percentage = Math.max(0, Math.min(100, Number(value) * 100 || 0))

  return (
    <article className="experience-metric">
      <div className="experience-metric-top">
        <span>{label}</span>
        <strong>{percentage.toFixed(0)}%</strong>
      </div>
      <div className="experience-track">
        <div className="experience-fill" style={{ width: `${percentage}%` }} />
      </div>
      <p>{detail}</p>
    </article>
  )
}

function ExperienceSkillGroup({ title, skills, details }) {
  return (
    <div className="experience-skill-group">
      <div className="experience-group-heading">
        <h4>{title}</h4>
        <span>{skills.length}</span>
      </div>

      {skills.length ? (
        <div className="experience-skill-list">
          {skills.map((skill) => {
            const detail = details?.[skill] || {}
            const level = detail.experience_level || 'mentioned'
            const weight = Number(detail.weight ?? 0)

            return (
              <div className="experience-skill-row" key={skill}>
                <strong>{skill}</strong>
                <span className={`experience-level level-${level}`}>
                  {level.replaceAll('_', ' ')}
                </span>
                <span className="experience-weight">{weight.toFixed(2)}</span>
              </div>
            )
          })}
        </div>
      ) : (
        <p className="experience-empty">No skills in this category.</p>
      )}
    </div>
  )
}

function formatExperienceDuration(years) {
  const value = Number(years) || 0
  const wholeYears = Math.floor(value)
  const months = Math.round((value - wholeYears) * 12)

  if (wholeYears === 0 && months === 0) return '0 months'
  if (wholeYears === 0) return `${months} month${months === 1 ? '' : 's'}`
  if (months === 0) return `${wholeYears} year${wholeYears === 1 ? '' : 's'}`

  return `${wholeYears} year${wholeYears === 1 ? '' : 's'} ${months} month${months === 1 ? '' : 's'}`
}

function ExperienceDurationCard({ durationBreakdown, requiredYears, experienceGap }) {
  const professionalYears = durationBreakdown?.professional_experience_years ?? 0
  const internshipYears = durationBreakdown?.internship_experience_years ?? 0
  const otherYears = durationBreakdown?.other_experience_years ?? 0
  const unclassifiedYears = durationBreakdown?.unclassified_experience_years ?? 0
  const detectedPeriods = durationBreakdown?.detected_periods || []

  return (
    <article className="experience-duration-card">
      <span>EXPERIENCE DURATION ANALYSIS</span>

      <div className="duration-breakdown">
        <div>
          <span>Professional</span>
          <strong>{formatExperienceDuration(professionalYears)}</strong>
        </div>
        <div>
          <span>Internship</span>
          <strong>{formatExperienceDuration(internshipYears)}</strong>
        </div>
        <div>
          <span>Other experience</span>
          <strong>{formatExperienceDuration(otherYears)}</strong>
        </div>
        <div>
          <span>Unclassified</span>
          <strong>{formatExperienceDuration(unclassifiedYears)}</strong>
        </div>
      </div>

      <p className="duration-requirement">
        {formatExperienceDuration(requiredYears)} professional experience requested
        {experienceGap > 0
          ? ` · ${formatExperienceDuration(experienceGap)} professional experience gap`
          : ' · Requirement met'}
      </p>

      <div className="duration-periods">
        <h4>Detected resume periods</h4>

        {detectedPeriods.length ? (
          <div className="duration-period-list">
            {detectedPeriods.map((period, index) => (
              <div className="duration-period" key={`${period.text}-${index}`}>
                <div>
                  <strong>{period.text}</strong>
                  <span>{period.context}</span>
                </div>

                <div className="duration-period-meta">
                  <span className={`duration-category ${(period.category || 'unclassified').replace('_experience_years', '')}`}>
                    {(period.category || 'unclassified')
                      .replaceAll('_experience_years', '')
                      .replaceAll('_', ' ')}
                  </span>
                  <strong>{formatExperienceDuration(period.duration_years)}</strong>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="experience-empty">
            No explicit experience durations were detected in the resume.
          </p>
        )}
      </div>
    </article>
  )
}

function App() {
  const [resume, setResume] = useState('')
  const [job, setJob] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [theme, setTheme] = useState(
    () => localStorage.getItem('intellihire-theme') || 'dark'
  )

  const score = Number(result?.hybrid_percentage) || 0

  const matchStatus = useMemo(() => {
    if (!result) return null
    if (score >= 70) return 'Strong Match'
    if (score >= 40) return 'Partial Match'
    return 'Weak Match'
  }, [result, score])

  function updateTheme() {
    const nextTheme = theme === 'dark' ? 'light' : 'dark'
    setTheme(nextTheme)
    localStorage.setItem('intellihire-theme', nextTheme)
  }

  function clearResults() {
    setResult(null)
    setError('')
  }

  function handleResumeChange(value) {
    setResume(value)
    clearResults()
  }

  function handleExtracted(text) {
    setResume(text)
    clearResults()
  }

  function loadSample() {
    setResume(
      'Python developer with 2 years of experience building REST APIs using FastAPI. Skilled in Python, SQL, MongoDB, Git and machine learning. Developed backend applications and worked on data analysis projects.'
    )

    setJob(
      'We are looking for a Python developer with experience in Python, FastAPI, SQL, Docker and machine learning. Candidates should have experience building REST APIs and working with databases. Knowledge of MongoDB and Git is preferred.'
    )

    clearResults()
  }

  async function analyzeMatch(event) {
    event.preventDefault()

    if (!resume.trim() || !job.trim()) {
      setError('Please provide both your resume and the job description.')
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
            : 'Unable to analyze this resume.'
        )
      }

      if (typeof data.hybrid_percentage !== 'number') {
        throw new Error('The backend returned an unexpected response.')
      }

      setResult(data)
    } catch (err) {
      setError(
        err.message || 'Unable to connect to IntelliHire. Check the backend.'
      )
    } finally {
      setLoading(false)
    }
  }

  const suggestions = Array.isArray(result?.suggestions)
    ? result.suggestions
    : []

  const matchedSkills = result?.skill_gap?.matched_skills || []
  const missingSkills = result?.skill_gap?.missing_skills || []
  const additionalSkills = result?.skill_gap?.extra_skills
    || result?.skill_gap?.additional_skills
    || []

  const preferredMissingSkills = result?.preferred_skill_gap?.missing_skills || []

  const experience = result?.experience_analysis
  const experienceFeatures = result?.experience_features
  const requiredExperience = experience?.required_skill_match
  const preferredExperience = experience?.preferred_skill_match
  const requiredSkillDetails = requiredExperience?.skill_details || {}
  const preferredSkillDetails = preferredExperience?.skill_details || {}
  const requiredSkillEntries = Object.keys(requiredSkillDetails)
  const preferredSkillEntries = Object.keys(preferredSkillDetails)
  const requiredExperienceYears = experience?.minimum_experience_years ?? 0
  const experienceGap = experienceFeatures?.experience_years_gap ?? 0
  const durationBreakdown = experience?.duration_breakdown

  return (
    <div className="app-shell" data-theme={theme}>
      <header className="topbar">
        <a className="brand" href="#home" aria-label="IntelliHire home">
          <div className="brand-mark">IH</div>
          <div className="brand-copy">
            <strong>IntelliHire</strong>
            <span>Resume Intelligence</span>
          </div>
        </a>

        <div className="topbar-right">
          <div className="system-status">
            <span className="status-dot" />
            AI workspace
          </div>

          <button
            className="theme-toggle"
            onClick={updateTheme}
            aria-label="Toggle color theme"
            type="button"
          >
            {theme === 'dark' ? '☀' : '◐'}
          </button>
        </div>
      </header>

      <main className="main-content" id="home">
        <section className="hero-section">
          <div className="hero-copy">
            <div className="eyebrow">
              <span className="eyebrow-line" />
              SMARTER CAREER MATCHING
            </div>

            <h1>
              Your next opportunity,
              <br />
              <span>understood by AI.</span>
            </h1>

            <p>
              Analyze your resume against a job description. Discover your
              strengths, identify skill gaps and understand how well you fit
              the role.
            </p>

            <div className="hero-points">
              <span>✦ Semantic analysis</span>
              <span>✦ Skill intelligence</span>
              <span>✦ Match insights</span>
            </div>
          </div>

          <div className="hero-visual" aria-hidden="true">
            <div className="visual-orbit orbit-one" />
            <div className="visual-orbit orbit-two" />
            <div className="visual-core">
              <span className="core-symbol">✳</span>
              <span>AI</span>
              <small>ANALYSIS</small>
            </div>
            <div className="floating-chip chip-one">01 · Skills</div>
            <div className="floating-chip chip-two">02 · Context</div>
            <div className="floating-chip chip-three">03 · Match</div>
          </div>
        </section>

        <section className="workspace-section">
          <div className="section-heading">
            <div>
              <span className="section-kicker">THE WORKSPACE</span>
              <h2>Analyze your compatibility</h2>
              <p>Start with your resume and the role you're targeting.</p>
            </div>

            <button
              className="sample-button"
              onClick={loadSample}
              disabled={loading}
              type="button"
            >
              ↗ Try sample data
            </button>
          </div>

          <form className="analysis-panel" onSubmit={analyzeMatch}>
            <div className="input-grid">
              <div className="input-column">
                <div className="input-heading">
                  <div className="input-icon">01</div>
                  <div>
                    <h3>Your resume</h3>
                    <p>Upload a PDF or paste your resume text.</p>
                  </div>
                </div>

                <ResumeUpload
                  onExtracted={handleExtracted}
                  disabled={loading}
                />

                <label className="field-label" htmlFor="resume-text">
                  Resume content
                </label>

                <textarea
                  id="resume-text"
                  className="content-input"
                  value={resume}
                  onChange={(event) => handleResumeChange(event.target.value)}
                  placeholder="Paste your resume here, including skills, experience, projects and education..."
                  disabled={loading}
                />

                <div className="character-count">
                  {resume.length.toLocaleString()} characters
                </div>
              </div>

              <div className="input-column">
                <div className="input-heading">
                  <div className="input-icon">02</div>
                  <div>
                    <h3>Target job</h3>
                    <p>Add the job description you're interested in.</p>
                  </div>
                </div>

                <div className="job-placeholder">
                  <span className="job-placeholder-icon">⌕</span>
                  <span>JOB DESCRIPTION</span>
                  <span className="job-placeholder-tag">Required</span>
                </div>

                <label className="field-label" htmlFor="job-description">
                  Job description
                </label>

                <textarea
                  id="job-description"
                  className="content-input job-input"
                  value={job}
                  onChange={(event) => {
                    setJob(event.target.value)
                    clearResults()
                  }}
                  placeholder="Paste the complete job description here. Include required skills, preferred qualifications and experience requirements..."
                  disabled={loading}
                />

                <div className="character-count">
                  {job.length.toLocaleString()} characters
                </div>
              </div>
            </div>

            {error && (
              <div className="error-message" role="alert">
                <span>!</span>
                {error}
              </div>
            )}

            <div className="analysis-footer">
              <p>
                <span className="privacy-symbol">◈</span>
                Your resume is analyzed by your IntelliHire backend.
              </p>

              <button
                className="analyze-button"
                type="submit"
                disabled={loading}
              >
                {loading ? (
                  <>
                    <span className="loading-spinner" />
                    Analyzing resume...
                  </>
                ) : (
                  <>
                    Analyze compatibility
                    <span>↗</span>
                  </>
                )}
              </button>
            </div>
          </form>
        </section>

        {result && (
          <section className="results-section" aria-live="polite">
            <div className="section-heading results-heading">
              <div>
                <span className="section-kicker">ANALYSIS COMPLETE</span>
                <h2>Your match insights</h2>
                <p>Here is how your resume compares with this opportunity.</p>
              </div>
              <span className="result-badge">✓ Analysis ready</span>
            </div>

            <div className="overview-grid">
              <article className="score-panel">
                <div className="score-panel-heading">
                  <span>OVERALL HYBRID MATCH</span>
                  <span className="score-sparkle">✳</span>
                </div>

                <div className="score-number">
                  {score.toFixed(1)}
                  <span>%</span>
                </div>

                <div className="score-track">
                  <div
                    className="score-fill"
                    style={{ width: `${Math.max(0, Math.min(100, score))}%` }}
                  />
                </div>

                <div className="score-bottom">
                  <strong>{matchStatus}</strong>
                  <span>Based on hybrid analysis</span>
                </div>
              </article>

              <MetricCard
                label="Semantic similarity"
                value={result.semantic_percentage}
                description="Meaning and contextual similarity"
              />

              <MetricCard
                label="TF-IDF similarity"
                value={result.tfidf_percentage}
                description="Textual and keyword similarity"
              />

              <MetricCard
                label="Skill coverage"
                value={result.skill_percentage}
                description="Required skill coverage"
              />
            </div>

            <div className="results-subheading">
              <div>
                <span className="section-kicker">SKILL INTELLIGENCE</span>
                <h2>Where you stand</h2>
              </div>
              <span className="skill-summary">
                {matchedSkills.length} matched · {missingSkills.length} missing
              </span>
            </div>

            <div className="skills-results-grid">
              <SkillList
                title="Matched required skills"
                skills={matchedSkills}
                type="matched"
                emptyMessage="No matching required skills were identified."
              />

              <SkillList
                title="Missing required skills"
                skills={missingSkills}
                type="missing"
                emptyMessage="No missing required skills were identified."
              />

              <SkillList
                title="Additional skills"
                skills={additionalSkills}
                type="additional"
                emptyMessage="No additional skills were identified."
              />
            </div>

            {preferredMissingSkills.length > 0 && (
              <div className="preferred-gap-panel">
                <div>
                  <span className="section-kicker">OPTIONAL QUALIFICATIONS</span>
                  <h3>Preferred skills to consider</h3>
                  <p>
                    These skills are preferred by the job description, but are
                    not counted as missing required qualifications.
                  </p>
                </div>

                <div className="skill-tags">
                  {preferredMissingSkills.map((skill) => (
                    <span className="skill-tag missing" key={skill}>
                      {skill}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {experience && experienceFeatures && (
              <section className="experience-section">
                <div className="results-subheading experience-heading">
                  <div>
                    <span className="section-kicker">EXPERIENCE INTELLIGENCE</span>
                    <h2>Beyond keyword matching</h2>
                  </div>
                  <span className="skill-summary">
                    Evidence-weighted skill analysis
                  </span>
                </div>

                <div className="experience-overview-grid">
                  <ExperienceMetric
                    label="Required skill coverage"
                    value={experienceFeatures.required_skill_coverage}
                    detail={`${requiredExperience?.matched_skills?.length || 0} of ${requiredExperience?.required_skill_count || 0} required skills found`}
                  />

                  <ExperienceMetric
                    label="Preferred skill coverage"
                    value={experienceFeatures.preferred_skill_coverage}
                    detail={`${preferredExperience?.matched_skills?.length || 0} of ${preferredExperience?.required_skill_count || 0} preferred skills found`}
                  />

                  <ExperienceDurationCard
                    durationBreakdown={durationBreakdown}
                    requiredYears={requiredExperienceYears}
                    experienceGap={experienceGap}
                  />
                </div>

                <div className="experience-skills-grid">
                  <ExperienceSkillGroup
                    title="Required skill evidence"
                    skills={requiredSkillEntries}
                    details={requiredSkillDetails}
                  />

                  <ExperienceSkillGroup
                    title="Preferred skill evidence"
                    skills={preferredSkillEntries}
                    details={preferredSkillDetails}
                  />
                </div>

                <div className="experience-flags">
                  <div>
                    <span>Learning skills</span>
                    <strong>{experienceFeatures.learning_skill_count}</strong>
                  </div>
                  <div>
                    <span>Negated skills</span>
                    <strong>{experienceFeatures.negated_skill_count}</strong>
                  </div>
                  <div>
                    <span>Conflicting skills</span>
                    <strong>{experienceFeatures.conflicting_skill_count}</strong>
                  </div>
                  <div>
                    <span>Critical requirements</span>
                    <strong>{experienceFeatures.critical_requirement_count}</strong>
                  </div>
                </div>

                <p className="experience-note">
                  Experience durations are heuristically classified from resume
                  text. Internship, project and other durations are shown
                  separately and are not added to professional experience. These
                  estimates are not independently verified. Skill weights
                  represent detected evidence, not a measure of actual proficiency.
                </p>
              </section>
            )}

            <div className="recommendation-panel">
              <div className="recommendation-icon">✳</div>
              <div className="recommendation-content">
                <span className="section-kicker">NEXT STEPS</span>
                <h3>Recommendations</h3>

                {suggestions.length ? (
                  <ul>
                    {suggestions.map((suggestion, index) => (
                      <li key={`${index}-${suggestion}`}>{suggestion}</li>
                    ))}
                  </ul>
                ) : (
                  <p>
                    No additional recommendations were returned for this
                    analysis.
                  </p>
                )}
              </div>
            </div>

            <p className="results-disclaimer">
              Match percentages are outputs of IntelliHire's current hybrid
              matching algorithm. They are indicators, not guarantees of
              hiring outcomes.
            </p>
          </section>
        )}

        <footer className="footer">
          <div className="footer-brand">
            <span className="footer-mark">IH</span>
            <strong>IntelliHire</strong>
          </div>
          <span>Understand your fit. Prepare your next move.</span>
          <span>AI Resume Intelligence</span>
        </footer>
      </main>
    </div>
  )
}

export default App
