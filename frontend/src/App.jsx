import { useState } from 'react'
import { session } from './api.js'
import AuthForm from './AuthForm.jsx'
import Events from './Events.jsx'
import Bookings from './Bookings.jsx'

export default function App() {
  const [user, setUser] = useState(session.get())
  const [page, setPage] = useState('events')

  const login = (value) => { session.set(value); setUser(value) }
  const logout = () => { session.clear(); setUser(null); setPage('events') }

  if (!user) return <AuthForm onLogin={login} />

  return (
    <>
      <header className="flex flex-wrap items-center gap-4 bg-plum px-4 py-3 text-white">
        <h1 className="mr-auto text-2xl font-extrabold text-marigold">Gatepass</h1>
        <button className="link" onClick={() => setPage('events')}>Events</button>
        <button className="link" onClick={() => setPage('bookings')}>My Bookings</button>
        <button className="link" onClick={logout}>Log out</button>
      </header>
      <main className="mx-auto max-w-5xl p-4">
        {page === 'events' ? <Events isAdmin={user.is_admin} /> : <Bookings />}
      </main>
    </>
  )
}
