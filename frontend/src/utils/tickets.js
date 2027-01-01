export const STATUS_OPTIONS = ['Open', 'In Progress', 'Resolved']
export const PRIORITY_OPTIONS = ['Low', 'Medium', 'High', 'Critical']
export const CATEGORY_OPTIONS = ['Technical', 'Billing', 'Account', 'Other']

export function createRequestGuard() {
  let sequence = 0
  return {
    begin() {
      sequence += 1
      return sequence
    },
    isLatest(candidate) {
      return candidate === sequence
    },
  }
}

export function buildTicketQuery({ search = '', status = '', priority = '' } = {}) {
  const params = new URLSearchParams()
  if (search.trim()) params.set('search', search.trim())
  if (status) params.set('status', status)
  if (priority) params.set('priority', priority)
  const query = params.toString()
  return query ? `?${query}` : ''
}

export function formatTimestamp(value) {
  if (!value) return 'unknown'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return 'unknown'
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(date)
}

export function formatApiError(error) {
  if (Array.isArray(error?.details)) {
    return error.details
      .map((detail) => {
        const field = detail.loc?.at(-1)
        return field ? `${field}: ${detail.msg}` : detail.msg
      })
      .join(' ')
  }
  return error instanceof Error ? error.message : 'The request could not be completed.'
}

export function validateTicketForm(form) {
  const errors = {}
  if (!form.customerName?.trim()) errors.customerName = 'Customer name is required.'
  else if (form.customerName.trim().length > 120) errors.customerName = 'Maximum 120 characters.'

  if (!form.email?.trim()) errors.email = 'Email is required.'
  else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.email.trim())) {
    errors.email = 'Enter a valid email address.'
  } else if (form.email.trim().length > 254) errors.email = 'Maximum 254 characters.'

  if (!form.title?.trim()) errors.title = 'Title is required.'
  else if (form.title.trim().length > 160) errors.title = 'Maximum 160 characters.'

  if (!form.description?.trim()) errors.description = 'Complaint description is required.'
  else if (form.description.trim().length > 5000) {
    errors.description = 'Maximum 5000 characters.'
  }

  return errors
}
