const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options.headers,
    },
  })

  const contentType = response.headers.get('content-type') || ''
  const body = contentType.includes('application/json') ? await response.json() : null
  if (!response.ok) {
    const error = new Error(body?.detail || `Request failed (${response.status})`)
    error.status = response.status
    error.details = body?.detail
    throw error
  }
  return body
}

function mapTicket(ticket) {
  return {
    id: ticket.id,
    customerName: ticket.customer_name,
    email: ticket.email,
    title: ticket.title,
    description: ticket.description,
    status: ticket.status,
    priority: ticket.priority,
    category: ticket.category,
    summary: ticket.summary,
    createdAt: ticket.created_at,
    updatedAt: ticket.updated_at,
  }
}

export async function fetchTickets(query = '') {
  const tickets = await request(`/api/tickets${query}`)
  return tickets.map(mapTicket)
}

export async function fetchDashboardStats() {
  return request('/api/dashboard/stats')
}

export async function createTicket(payload) {
  return mapTicket(await request('/api/tickets', {
    method: 'POST',
    body: JSON.stringify(payload),
  }))
}

export async function updateTicketStatus(ticketId, status) {
  return mapTicket(await request(`/api/tickets/${ticketId}/status`, {
    method: 'PATCH',
    body: JSON.stringify({ status }),
  }))
}

export async function analyzeTicket(ticketId) {
  return request(`/api/tickets/${ticketId}/analyze`, {
    method: 'POST',
  })
}

export async function acceptTicketAnalysis(ticketId, payload) {
  return mapTicket(await request(`/api/tickets/${ticketId}/analysis`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  }))
}
