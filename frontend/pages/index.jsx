import Link from 'next/link'
import { useEffect, useState } from 'react'

function apiHeaders() {
  const token = typeof localStorage !== 'undefined' ? localStorage.getItem('hm_token') : null
  return {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  }
}

export default function Dashboard() {
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loadData()
  }, [])

  async function loadData() {
    try {
      const pRes = await fetch('/api/v1/projects/', { headers: apiHeaders() })
      if (pRes.ok) setProjects(await pRes.json())
    } catch (err) {
      setError(err.message || 'Failed to load data')
    } finally {
      setLoading(false)
    }
  }

  async function createProject(e) {
    e.preventDefault()
    const form = e.target
    const res = await fetch('/api/v1/projects/', {
      method: 'POST',
      headers: apiHeaders(),
      body: JSON.stringify({
        name: form.elements.name.value,
        slug: form.elements.slug.value,
        description: form.elements.description.value,
      }),
    })
    if (res.ok) {
      form.reset()
      const created = await res.json()
      setProjects([...projects, created])
    } else {
      alert('Failed to create project')
    }
  }

  if (loading) return <div className="page">Loading…</div>

  return (
    <div className="page">
      <h1>Overview</h1>

      <div className="stat-row">
        <div className="stat-card">
          <div className="stat-value">{projects.length}</div>
          <div className="stat-label">Projects</div>
        </div>
      </div>

      <h2>Projects</h2>
      <form className="form-inline" onSubmit={createProject}>
        <input name="name" type="text" required placeholder="Project name" className="input" />
        <input name="slug" type="text" required placeholder="slug" className="input" />
        <input name="description" type="text" placeholder="Description" className="input" />
        <button type="submit" className="btn-primary">Create Project</button>
      </form>

      <ul className="list">
        {projects.length === 0 ? (
          <li className="empty">No projects yet. Create one to get started.</li>
        ) : (
          projects.map((p) => (
            <li key={p.id} className="list-item">
              <span className="name">{p.name}</span>
              <span className="meta">{p.slug}</span>
            </li>
          ))
        )}
      </ul>
      {error && <p className="error">{error}</p>}
    </div>
  )
}
