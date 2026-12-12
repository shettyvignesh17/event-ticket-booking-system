import { useEffect, useState } from 'react'
import { api, money, when } from './api.js'

export default function Bookings() {
  const [bookings, setBookings] = useState(null)
  const [error, setError] = useState('')
  const load = () => api('/bookings/me').then(setBookings).catch((e) => setError(e.message))
  useEffect(() => { load() }, [])

  const cancel = (id) =>
    api(`/bookings/${id}/cancel`, 'POST').then(load).catch((e) => setError(e.message))

  return (
    <div className="space-y-4">
      <h2 className="text-3xl font-extrabold">My Bookings</h2>
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {!bookings && !error && <p>Loading bookings…</p>}
      {bookings?.length === 0 && <p>No bookings yet. Pick an event to get started.</p>}
      {bookings?.map((b) => (
        <article key={b.id} className="flex flex-wrap items-center gap-3 rounded-2xl bg-white p-4 shadow-md">
          <div className="mr-auto">
            <h3 className="text-lg font-extrabold">{b.event_name}</h3>
            <p>{b.venue}, {when(b.starts_at)}</p>
            <p>{b.tickets} ticket(s), {money(b.total_price)}, booked {when(b.booked_at)}</p>
          </div>
          <span className="font-semibold capitalize">{b.status}</span>
          {b.can_cancel && <button className="btn" onClick={() => cancel(b.id)}>Cancel</button>}
        </article>
      ))}
    </div>
  )
}
