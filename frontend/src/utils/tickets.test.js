import test from 'node:test'
import assert from 'node:assert/strict'
import {
  buildTicketQuery,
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
