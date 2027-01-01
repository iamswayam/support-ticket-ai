import { useEffect, useRef, useState } from 'react'
import {
  acceptTicketAnalysis,
  analyzeTicket,
  createTicket,
  fetchDashboardStats,
  fetchTickets,
  updateTicketStatus,
} from './api/tickets'
import {
  CATEGORY_OPTIONS,
  STATUS_OPTIONS,
  PRIORITY_OPTIONS,
  formatApiError,
  formatTimestamp,
  buildTicketQuery,
  validateTicketForm,
  createRequestGuard,
} from './utils/tickets'
import './App.css'

const EMPTY_FORM = {
  customerName: '',
  email: '',
  title: '',
  description: '',
}

function DashboardCards({ stats }) {
  const cards = [
    ['Total tickets', stats.total],
    ['Open tickets', stats.open],
    ['Resolved tickets', stats.resolved],
    ['Critical priority', stats.critical],
  ]

  return (
    <section className="dashboard-grid" aria-label="Ticket dashboard">
      {cards.map(([label, value]) => (
        <article className="stat-card" key={label}>
          <span>{label}</span>
          <strong>{value}</strong>
        </article>
      ))}
    </section>
  )
}

function TicketForm({ onCreated }) {
  const [form, setForm] = useState(EMPTY_FORM)
  const [fieldErrors, setFieldErrors] = useState({})
  const [submitError, setSubmitError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  function updateField(event) {
    const { name, value } = event.target
    setForm((current) => ({ ...current, [name]: value }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    const errors = validateTicketForm(form)
    setFieldErrors(errors)
    if (Object.keys(errors).length > 0) return

    setSubmitting(true)
    setSubmitError('')
    try {
      await createTicket({
        customer_name: form.customerName.trim(),
        email: form.email.trim(),
        title: form.title.trim(),
        description: form.description.trim(),
      })
      setForm(EMPTY_FORM)
      onCreated()
    } catch (error) {
      setSubmitError(formatApiError(error))
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <section className="panel create-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">New request</p>
          <h2>Create ticket</h2>
        </div>
      </div>
      <form className="ticket-form" onSubmit={handleSubmit} noValidate>
        <label>
          Customer name
          <input
            name="customerName"
            value={form.customerName}
            onChange={updateField}
            maxLength={120}
            aria-invalid={Boolean(fieldErrors.customerName)}
          />
          {fieldErrors.customerName ? <small>{fieldErrors.customerName}</small> : null}
        </label>
        <label>
          Email
          <input
            name="email"
            type="email"
            value={form.email}
            onChange={updateField}
            maxLength={254}
            aria-invalid={Boolean(fieldErrors.email)}
          />
          {fieldErrors.email ? <small>{fieldErrors.email}</small> : null}
        </label>
        <label className="wide-field">
          Title
          <input
            name="title"
            value={form.title}
            onChange={updateField}
            maxLength={160}
            aria-invalid={Boolean(fieldErrors.title)}
          />
          {fieldErrors.title ? <small>{fieldErrors.title}</small> : null}
        </label>
        <label className="wide-field">
          Complaint
          <textarea
            name="description"
            value={form.description}
            onChange={updateField}
            maxLength={5000}
            rows={5}
            aria-invalid={Boolean(fieldErrors.description)}
          />
          {fieldErrors.description ? <small>{fieldErrors.description}</small> : null}
        </label>
        {submitError ? <p className="form-error wide-field" role="alert">{submitError}</p> : null}
        <button className="primary-button wide-field" type="submit" disabled={submitting}>
          {submitting ? 'Creating...' : 'Create ticket'}
        </button>
      </form>
    </section>
  )
}

function TicketRow({ ticket, onStatusChange, onAnalyze, updating, analyzing, accepting }) {
  return (
    <article className="ticket-row">
      <div className="ticket-main">
        <div className="ticket-title-line">
          <h3>{ticket.title}</h3>
          <span className={`badge badge-${ticket.status.toLowerCase().replaceAll(' ', '-')}`}>
            {ticket.status}
          </span>
        </div>
        <p>{ticket.description}</p>
        <div className="ticket-meta">
          <span>{ticket.customerName}</span>
          <span>{ticket.email}</span>
          <span>Created {formatTimestamp(ticket.createdAt)}</span>
        </div>
      </div>
      <div className="ticket-actions">
        <button
          type="button"
          className="secondary-button"
          disabled={analyzing || accepting}
          onClick={() => onAnalyze(ticket)}
        >
          {analyzing ? 'Analyzing...' : 'Analyze'}
        </button>
        <label>
          Status
          <select
            value={ticket.status}
            disabled={updating}
            onChange={(event) => onStatusChange(ticket.id, event.target.value)}
          >
            {STATUS_OPTIONS.map((status) => (
              <option key={status} value={status}>{status}</option>
            ))}
          </select>
        </label>
        <span className={`priority priority-${(ticket.priority || 'unassigned').toLowerCase()}`}>
          {ticket.priority || 'Unassigned'}
        </span>
      </div>
    </article>
  )
}

function TicketList({
  tickets,
  onStatusChange,
  onAnalyze,
  updatingId,
  analyzingId,
  acceptingAnalysis,
  loading,
  error,
}) {
  return (
    <section className="panel ticket-list-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Inbox</p>
          <h2>Tickets</h2>
        </div>
        <span className="ticket-count">{tickets.length}</span>
      </div>
      {loading ? <p className="empty-state">Loading tickets...</p> : null}
      {error ? <p className="form-error" role="alert">{error}</p> : null}
      {!loading && !error && tickets.length === 0 ? (
        <p className="empty-state">No tickets match the current filters.</p>
      ) : null}
      <div className="ticket-list">
        {tickets.map((ticket) => (
          <TicketRow
            key={ticket.id}
            ticket={ticket}
            onStatusChange={onStatusChange}
            onAnalyze={onAnalyze}
            updating={updatingId === ticket.id}
            analyzing={analyzingId === ticket.id}
            accepting={acceptingAnalysis}
          />
        ))}
      </div>
    </section>
  )
}

function AnalysisPanel({
  ticket,
  draft,
  onDraftChange,
  onAccept,
  onDiscard,
  accepting,
  error,
}) {
  if (!ticket) return null
  if (!draft) {
    return (
      <section className="panel analysis-panel" aria-label="AI analysis review">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Human review</p>
            <h2>Analysis for {ticket.title}</h2>
          </div>
          <span className="source-badge">Analyzing...</span>
        </div>
        {error ? (
          <>
            <p className="form-error" role="alert">{error}</p>
            <button type="button" className="secondary-button" onClick={onDiscard}>Close</button>
          </>
        ) : (
          <p className="empty-state">Waiting for provider or fallback analysis...</p>
        )}
      </section>
    )
  }

  return (
    <section className="panel analysis-panel" aria-label="AI analysis review">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Human review</p>
          <h2>Analysis for {ticket.title}</h2>
        </div>
        <span className={`source-badge source-${draft.source}`}>
          {draft.source === 'llm' ? 'Groq analysis' : 'Deterministic fallback'}
        </span>
      </div>
      {draft.provider_error ? (
        <p className="analysis-warning" role="status">{draft.provider_error}</p>
      ) : null}
      {error ? <p className="form-error" role="alert">{error}</p> : null}
      <div className="analysis-form">
        <label className="wide-field">
          Summary
          <textarea
            value={draft.summary}
            maxLength={500}
            rows={3}
            onChange={(event) => onDraftChange({ summary: event.target.value })}
          />
        </label>
        <label>
          Category
          <select
            value={draft.category}
            onChange={(event) => onDraftChange({ category: event.target.value })}
          >
            {CATEGORY_OPTIONS.map((category) => (
              <option key={category} value={category}>{category}</option>
            ))}
          </select>
        </label>
        <label>
          Priority
          <select
            value={draft.priority}
            onChange={(event) => onDraftChange({ priority: event.target.value })}
          >
            {PRIORITY_OPTIONS.map((priority) => (
              <option key={priority} value={priority}>{priority}</option>
            ))}
          </select>
        </label>
        <div className="analysis-actions wide-field">
          <button type="button" className="secondary-button" onClick={onDiscard} disabled={accepting}>
            Discard
          </button>
          <button type="button" className="primary-button" onClick={onAccept} disabled={accepting || !draft.summary}>
            {accepting ? 'Saving...' : 'Accept analysis'}
          </button>
        </div>
      </div>
    </section>
  )
}

export default function App() {
  const [stats, setStats] = useState({ total: 0, open: 0, resolved: 0, critical: 0 })
  const [tickets, setTickets] = useState([])
  const [searchInput, setSearchInput] = useState('')
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [priorityFilter, setPriorityFilter] = useState('')
  const [loading, setLoading] = useState(true)
  const [pageError, setPageError] = useState('')
  const [updatingId, setUpdatingId] = useState(null)
  const requestSequence = useRef(createRequestGuard())
  const [analyzingId, setAnalyzingId] = useState(null)
  const [analysisTicket, setAnalysisTicket] = useState(null)
  const [analysisDraft, setAnalysisDraft] = useState(null)
  const [analysisError, setAnalysisError] = useState('')
  const [acceptingAnalysis, setAcceptingAnalysis] = useState(false)
  const analysisSequence = useRef(createRequestGuard())
  const searchFilterRef = useRef('')
  const statusFilterRef = useRef('')
  const priorityFilterRef = useRef('')

  async function loadData() {
    const sequence = requestSequence.current.begin()
    setLoading(true)
    setPageError('')
    try {
      const [ticketRows, dashboardStats] = await Promise.all([
        fetchTickets(buildTicketQuery({
          search: searchFilterRef.current,
          status: statusFilterRef.current,
          priority: priorityFilterRef.current,
        })),
        fetchDashboardStats(),
      ])
      if (!requestSequence.current.isLatest(sequence)) return
      setTickets(ticketRows)
      setStats(dashboardStats)
    } catch (error) {
      if (!requestSequence.current.isLatest(sequence)) return
      setPageError(formatApiError(error))
    } finally {
      if (requestSequence.current.isLatest(sequence)) setLoading(false)
    }
  }

  useEffect(() => {
    const sequence = requestSequence.current.begin()
    Promise.all([
      fetchTickets(buildTicketQuery({ search, status: statusFilter, priority: priorityFilter })),
      fetchDashboardStats(),
    ])
      .then(([ticketRows, dashboardStats]) => {
        if (!requestSequence.current.isLatest(sequence)) return
        setTickets(ticketRows)
        setStats(dashboardStats)
      })
      .catch((error) => {
        if (!requestSequence.current.isLatest(sequence)) return
        setPageError(formatApiError(error))
      })
      .finally(() => {
        if (requestSequence.current.isLatest(sequence)) setLoading(false)
      })
  }, [search, statusFilter, priorityFilter])

  function handleSearch(event) {
    event.preventDefault()
    const nextSearch = searchInput.trim()
    if (nextSearch === search) {
      searchFilterRef.current = nextSearch
      loadData()
      return
    }
    searchFilterRef.current = nextSearch
    setLoading(true)
    setSearch(nextSearch)
  }

  function clearFilters() {
    const hasAppliedFilters = Boolean(search || statusFilter || priorityFilter)
    if (!hasAppliedFilters && !searchInput) {
      loadData()
      return
    }
    setLoading(true)
    setSearchInput('')
    searchFilterRef.current = ''
    statusFilterRef.current = ''
    priorityFilterRef.current = ''
    if (!hasAppliedFilters) {
      loadData()
      return
    }
    setSearch('')
    setStatusFilter('')
    setPriorityFilter('')
  }

  async function handleStatusChange(ticketId, status) {
    setUpdatingId(ticketId)
    setPageError('')
    try {
      await updateTicketStatus(ticketId, status)
      await loadData()
    } catch (error) {
      setPageError(formatApiError(error))
    } finally {
      setUpdatingId(null)
    }
  }

  function handleCreated() {
    loadData()
  }

  async function handleAnalyze(ticket) {
    if (acceptingAnalysis) return
    const sequence = analysisSequence.current.begin()
    setAnalyzingId(ticket.id)
    setAnalysisTicket(ticket)
    setAnalysisDraft(null)
    setAnalysisError('')
    try {
      const result = await analyzeTicket(ticket.id)
      if (!analysisSequence.current.isLatest(sequence)) return
      setAnalysisDraft({
        summary: result.summary,
        category: result.category,
        priority: result.priority,
        source: result.source,
        provider_error: result.provider_error,
      })
    } catch (error) {
      if (!analysisSequence.current.isLatest(sequence)) return
      setAnalysisError(formatApiError(error))
    } finally {
      if (analysisSequence.current.isLatest(sequence)) setAnalyzingId(null)
    }
  }

  function updateAnalysisDraft(fields) {
    setAnalysisDraft((current) => current ? { ...current, ...fields } : current)
  }

  function discardAnalysis() {
    analysisSequence.current.begin()
    setAnalysisTicket(null)
    setAnalysisDraft(null)
    setAnalysisError('')
  }

  async function acceptAnalysis() {
    if (!analysisTicket || !analysisDraft) return
    const summary = analysisDraft.summary.trim()
    if (!summary || summary.length > 500) {
      setAnalysisError('Summary must contain between 1 and 500 characters.')
      return
    }
    setAcceptingAnalysis(true)
    setAnalysisError('')
    try {
      await acceptTicketAnalysis(analysisTicket.id, {
        summary,
        category: analysisDraft.category,
        priority: analysisDraft.priority,
      })
      setAnalysisTicket(null)
      setAnalysisDraft(null)
      await loadData()
    } catch (error) {
      setAnalysisError(formatApiError(error))
    } finally {
      setAcceptingAnalysis(false)
    }
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <p className="eyebrow">Support operations</p>
          <h1>Ticket dashboard</h1>
        </div>
      </header>
      <DashboardCards stats={stats} />
      <section className="management-layout">
        <TicketForm onCreated={handleCreated} />
        <div className="list-column">
          <section className="filter-bar" aria-label="Ticket filters">
            <form onSubmit={handleSearch} className="search-form">
              <label>
                Search
                <input
                  value={searchInput}
                  onChange={(event) => setSearchInput(event.target.value)}
                  placeholder="Title or customer"
                />
              </label>
              <button type="submit" className="secondary-button">Search</button>
            </form>
            <label>
              Status
              <select value={statusFilter} onChange={(event) => {
                setLoading(true)
                statusFilterRef.current = event.target.value
                setStatusFilter(event.target.value)
              }}>
                <option value="">All statuses</option>
                {STATUS_OPTIONS.map((status) => (
                  <option key={status} value={status}>{status}</option>
                ))}
              </select>
            </label>
            <label>
              Priority
              <select value={priorityFilter} onChange={(event) => {
                setLoading(true)
                priorityFilterRef.current = event.target.value
                setPriorityFilter(event.target.value)
              }}>
                <option value="">All priorities</option>
                {PRIORITY_OPTIONS.map((priority) => (
                  <option key={priority} value={priority}>{priority}</option>
                ))}
              </select>
            </label>
            <button type="button" className="text-button" onClick={clearFilters}>Clear</button>
          </section>
          {analysisTicket ? (
            <AnalysisPanel
              ticket={analysisTicket}
              draft={analysisDraft}
              onDraftChange={updateAnalysisDraft}
              onAccept={acceptAnalysis}
              onDiscard={discardAnalysis}
              accepting={acceptingAnalysis}
              error={analysisError}
            />
          ) : null}
          <TicketList
            tickets={tickets}
            onStatusChange={handleStatusChange}
            onAnalyze={handleAnalyze}
            updatingId={updatingId}
            analyzingId={analyzingId}
            acceptingAnalysis={acceptingAnalysis}
            loading={loading}
            error={pageError}
          />
        </div>
      </section>
    </main>
  )
}
