import { useCallback, useEffect, useState } from 'react'
import { api, money } from './api.js'
import EventCard from './EventCard.jsx'
import EventForm from './EventForm.jsx'

const FILTERS = [
  ['name', 'Name'], ['venue', 'Venue'], ['category', 'Category'],
  ['date_from', 'From date', 'date'], ['date_to', 'To date', 'date'],
  ['min_price', 'Min price', 'number'], ['max_price', 'Max price', 'number'],
]

// Drops empty filters and turns local dates into full-day ISO timestamps.
function toQuery(filters) {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(filters)) {
    if (!value) continue
    const time = key === 'date_from' ? 'T00:00:00' : 'T23:59:59'
    params.set(key, key.startsWith('date') ? new Date(value + time).toISOString() : value)
  }
  return params.toString()
}

export default function Events({ isAdmin }) {
  const [events, setEvents] = useState(null)
  const [query, setQuery] = useState('')
  const [editing, setEditing] = useState(null)
  const [message, setMessage] = useState('')

  const load = useCallback(() =>
    api(query ? `/events/search?${query}` : '/events')
      .then(setEvents).catch((e) => setMessage(e.message)), [query])
  useEffect(() => { load() }, [load])

  async function run(action, success) {
    try {
      const result = await action()
      setMessage(typeof success === 'function' ? success(result) : success)
      await load()
      return true
    } catch (e) { setMessage(e.message); return false }
  }

  const save = async (data) => {
    const ok = await run(() => editing
      ? api(`/events/${editing.id}`, 'PUT', data)
      : api('/events', 'POST', data), 'Event saved')
    if (ok) setEditing(null)
    return ok
  }

  return (
    <div className="space-y-6">
      {isAdmin && <EventForm key={editing?.id ?? 'new'} event={editing}
                             onSave={save} onCancel={() => setEditing(null)} />}
      <form className="grid grid-cols-2 gap-2 md:grid-cols-4"
            onSubmit={(e) => { e.preventDefault(); setQuery(toQuery(Object.fromEntries(new FormData(e.target)))) }}
            onReset={() => setQuery('')}>
        {FILTERS.map(([key, label, type = 'text']) => (
          <label key={key} className="text-sm font-semibold">
            {label}<input className="field font-normal" name={key} type={type} />
          </label>
        ))}
        <div className="flex items-end gap-3">
          <button className="btn">Search</button>
          <button type="reset" className="link">Clear</button>
        </div>
      </form>
      {message && <p role="status" className="rounded-md bg-marigold/30 p-3 font-semibold">{message}</p>}
      <h2 className="text-3xl font-extrabold">Upcoming events</h2>
      {events?.length === 0 && <p>No events match. Clear the filters or check back later.</p>}
      {!events && <p>Loading events…</p>}
      <div className="grid items-start gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {events?.map((event) => (
          <EventCard key={event.id} event={event} isAdmin={isAdmin} onEdit={setEditing}
            onBook={(ev, tickets) => run(() => api(`/events/${ev.id}/book`, 'POST', { tickets }),
              (b) => `Booked ${b.tickets} for ${b.event_name}: ${money(b.total_price)}`)}
            onAddSeats={(ev, seats) => run(() => api(`/events/${ev.id}/add-seats`, 'POST', { seats }), 'Seats added')}
            onDelete={(ev) => window.confirm(`Delete ${ev.name}?`) &&
              run(() => api(`/events/${ev.id}`, 'DELETE'), 'Event deleted')} />
        ))}
      </div>
    </div>
  )
}
