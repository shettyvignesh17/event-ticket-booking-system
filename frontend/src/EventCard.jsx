import { useState } from 'react'
import { money, when } from './api.js'

export default function EventCard({ event, isAdmin, onBook, onEdit, onDelete, onAddSeats }) {
  const [tickets, setTickets] = useState(1)
  const [extra, setExtra] = useState(10)
  const soldOut = event.seats === 0
  const started = new Date(event.starts_at) <= new Date()

  return (
    <article className="overflow-x-clip rounded-2xl bg-white shadow-md">
      <div className="p-4">
        <h3 className="text-xl font-extrabold">{event.name}</h3>
        <p>{event.venue}</p>
        <p>{when(event.starts_at)}</p>
        <p className="text-sm opacity-70">{event.category}, code {event.code}</p>
      </div>
      <div className="stub space-y-3 p-4">
        <p className="flex justify-between font-semibold">
          <span>{money(event.price)}</span>
          <span>{soldOut ? 'Sold out' : `${event.seats} seats left`}</span>
        </p>
        <div className="flex gap-2">
          <input className="field" type="number" min="1" max={event.seats} value={tickets}
                 aria-label="Number of tickets" onChange={(e) => setTickets(e.target.value)} />
          <button className="btn" disabled={soldOut || started}
                  onClick={() => onBook(event, Number(tickets))}>Book</button>
        </div>
        {isAdmin && (
          <div className="flex flex-wrap items-center gap-3">
            <input className="field !w-20" type="number" min="1" value={extra}
                   aria-label="Seats to add" onChange={(e) => setExtra(e.target.value)} />
            <button className="link" onClick={() => onAddSeats(event, Number(extra))}>Add seats</button>
            <button className="link" onClick={() => onEdit(event)}>Edit</button>
            <button className="link text-red-700" onClick={() => onDelete(event)}>Delete</button>
          </div>
        )}
      </div>
    </article>
  )
}
