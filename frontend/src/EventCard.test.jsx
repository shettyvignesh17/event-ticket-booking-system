import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, test } from 'vitest'
import EventCard from './EventCard.jsx'

const event = { id: 1, name: 'Gig', venue: 'Hall', category: 'concert', code: 'G1',
                price: 100, seats: 5, starts_at: '2999-01-01T00:00:00Z' }
const disabled = (changes) => {
  render(<EventCard event={{ ...event, ...changes }} />)
  return screen.getByRole('button', { name: 'Book' }).disabled
}
afterEach(cleanup)

test('Book is enabled for an open event', () => expect(disabled({})).toBe(false))
test('Book is disabled when sold out', () => expect(disabled({ seats: 0 })).toBe(true))
test('Book is disabled once started', () =>
  expect(disabled({ starts_at: '2000-01-01T00:00:00Z' })).toBe(true))
