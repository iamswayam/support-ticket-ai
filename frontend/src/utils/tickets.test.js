import test from 'node:test'
import assert from 'node:assert/strict'
import {
  buildTicketQuery,
  createRequestGuard,
  formatApiError,
  formatTimestamp,
  validateTicketForm,
} from './tickets.js'

test('buildTicketQuery combines search, status and priority', () => {
  assert.equal(
    buildTicketQuery({ search: 'Asha', status: 'Open', priority: 'High' }),
    '?search=Asha&status=Open&priority=High',
  )
})

test('buildTicketQuery ignores blank search and unset filters', () => {
  assert.equal(buildTicketQuery({ search: '   ', status: '', priority: '' }), '')
})

test('validateTicketForm rejects blank and invalid fields', () => {
  const errors = validateTicketForm({
    customerName: ' ',
    email: 'invalid',
    title: '',
    description: '',
  })

  assert.equal(errors.customerName, 'Customer name is required.')
  assert.equal(errors.email, 'Enter a valid email address.')
  assert.equal(errors.title, 'Title is required.')
  assert.equal(errors.description, 'Complaint description is required.')
})

test('validateTicketForm accepts bounded values', () => {
  const errors = validateTicketForm({
    customerName: 'Asha Rao',
    email: 'asha@example.com',
    title: 'Cannot log in',
    description: 'Password reset is not working.',
  })

  assert.deepEqual(errors, {})
})

test('formatApiError extracts Pydantic field details', () => {
  const error = new Error('Validation failed')
  error.details = [{ loc: ['body', 'email'], msg: 'invalid email' }]
  assert.equal(formatApiError(error), 'email: invalid email')
})

test('formatTimestamp rejects invalid values', () => {
  assert.equal(formatTimestamp('not-a-date'), 'unknown')
})

test('createRequestGuard ignores stale async responses', () => {
  const guard = createRequestGuard()
  const first = guard.begin()
  const second = guard.begin()

  assert.equal(guard.isLatest(first), false)
  assert.equal(guard.isLatest(second), true)
})

test('request guard keeps analysis, status and filter refresh sequences isolated', () => {
  const filterGuard = createRequestGuard()
  const analysisGuard = createRequestGuard()
  const statusGuard = createRequestGuard()

  const filterRequest = filterGuard.begin()
  const analysisRequest = analysisGuard.begin()
  const statusRequest = statusGuard.begin()

  assert.equal(filterGuard.isLatest(filterRequest), true)
  assert.equal(analysisGuard.isLatest(analysisRequest), true)
  assert.equal(statusGuard.isLatest(statusRequest), true)

  const newestFilter = filterGuard.begin()
  const discardedAnalysis = analysisGuard.begin()

  assert.equal(filterGuard.isLatest(filterRequest), false)
  assert.equal(filterGuard.isLatest(newestFilter), true)
  assert.equal(analysisGuard.isLatest(analysisRequest), false)
  assert.equal(analysisGuard.isLatest(discardedAnalysis), true)
  assert.equal(statusGuard.isLatest(statusRequest), true)
})
