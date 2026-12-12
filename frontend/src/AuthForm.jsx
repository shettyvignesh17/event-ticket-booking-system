import { useState } from 'react'
import { api } from './api.js'

export default function AuthForm({ onLogin }) {
  const [isNew, setIsNew] = useState(false)
  const [error, setError] = useState('')

  async function submit(e) {
    e.preventDefault()
    try {
      const body = Object.fromEntries(new FormData(e.target))
      onLogin(await api(`/auth/${isNew ? 'register' : 'login'}`, 'POST', body))
    } catch (err) { setError(err.message) }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-plum p-4">
      <form onSubmit={submit} className="w-full max-w-sm space-y-4 rounded-2xl bg-paper p-6">
        <h1 className="text-4xl font-extrabold">Gatepass</h1>
        <p>{isNew ? 'Create an account to book tickets.' : 'Log in to book your next night out.'}</p>
        <input className="field" name="email" type="email" placeholder="Email" required />
        <input className="field" name="password" type="password" minLength={8}
               placeholder="Password (8+ characters)" required />
        {error && <p role="alert" className="text-red-700">{error}</p>}
        <button className="btn w-full">{isNew ? 'Register' : 'Log in'}</button>
        <button type="button" className="link" onClick={() => { setIsNew(!isNew); setError('') }}>
          {isNew ? 'I already have an account' : 'Create an account'}
        </button>
      </form>
    </main>
  )
}
