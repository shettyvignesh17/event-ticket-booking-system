const FIELDS = [
  ['code', 'Event code'], ['name', 'Name'], ['venue', 'Venue'], ['category', 'Category'],
  ['starts_at', 'Date and time', 'datetime-local'], ['price', 'Ticket price', 'number'],
  ['seats', 'Seats available', 'number'],
]

// Converts an ISO time to the local format a datetime-local input expects.
const toLocal = (iso) => {
  const d = new Date(iso)
  return new Date(d - d.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}

export default function EventForm({ event, onSave, onCancel }) {
  async function submit(e) {
    e.preventDefault()
    const form = e.target
    const data = Object.fromEntries(new FormData(form))
    const saved = await onSave({
      ...data, price: Number(data.price), seats: Number(data.seats),
      starts_at: new Date(data.starts_at).toISOString(),
    })
    if (saved) form.reset()
  }

  return (
    <form onSubmit={submit} className="grid gap-3 rounded-2xl bg-marigold/20 p-4 sm:grid-cols-2">
      <h2 className="text-xl font-extrabold sm:col-span-2">{event ? 'Update event' : 'Add event'}</h2>
      {FIELDS.map(([key, label, type = 'text']) => (
        <label key={key} className="font-semibold">
          {label}
          <input className="field font-normal" name={key} type={type} required
                 min={type === 'number' ? 0 : undefined} step={key === 'price' ? '0.01' : undefined}
                 defaultValue={event && (key === 'starts_at' ? toLocal(event[key]) : event[key])} />
        </label>
      ))}
      <div className="flex items-end gap-3">
        <button className="btn">{event ? 'Save changes' : 'Add event'}</button>
        {event && <button type="button" className="link" onClick={onCancel}>Cancel edit</button>}
      </div>
    </form>
  )
}
