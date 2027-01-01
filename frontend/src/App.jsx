import { useEffect, useRef, useState } from 'react'
import {
  createTicket,
  fetchDashboardStats,
  fetchTickets,
  updateTicketStatus,
} from './api/tickets'
import {
  STATUS_OPTIONS,
  PRIORITY_OPTIONS,
  formatApiError,
  formatTimestamp,
  buildTicketQuery,
  validateTicketForm,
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

function TicketRow({ ticket, onStatusChange, updating }) {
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

function TicketList({ tickets, onStatusChange, updatingId, loading, error }) {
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
            updating={updatingId === ticket.id}
          />
        ))}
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
  const requestSequence = useRef(0)

  async function loadData() {
    const sequence = ++requestSequence.current
    setLoading(true)
    setPageError('')
    try {
      const [ticketRows, dashboardStats] = await Promise.all([
        fetchTickets(buildTicketQuery({ search, status: statusFilter, priority: priorityFilter })),
        fetchDashboardStats(),
      ])
      if (sequence !== requestSequence.current) return
      setTickets(ticketRows)
      setStats(dashboardStats)
    } catch (error) {
      if (sequence !== requestSequence.current) return
      setPageError(formatApiError(error))
    } finally {
      if (sequence === requestSequence.current) setLoading(false)
    }
  }

  useEffect(() => {
    const sequence = ++requestSequence.current
    Promise.all([
      fetchTickets(buildTicketQuery({ search, status: statusFilter, priority: priorityFilter })),
      fetchDashboardStats(),
    ])
      .then(([ticketRows, dashboardStats]) => {
        if (sequence !== requestSequence.current) return
        setTickets(ticketRows)
        setStats(dashboardStats)
      })
      .catch((error) => {
        if (sequence !== requestSequence.current) return
        setPageError(formatApiError(error))
      })
      .finally(() => {
        if (sequence === requestSequence.current) setLoading(false)
      })
  }, [search, statusFilter, priorityFilter])

  function handleSearch(event) {
    event.preventDefault()
    const nextSearch = searchInput.trim()
    if (nextSearch === search) {
      loadData()
      return
    }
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
          <TicketList
            tickets={tickets}
            onStatusChange={handleStatusChange}
            updatingId={updatingId}
            loading={loading}
            error={pageError}
          />
        </div>
      </section>
    </main>
  )
}
