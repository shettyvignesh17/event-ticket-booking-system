// Small fetch wrapper: adds the JWT and turns API errors into Error messages.
export const session = {
  get: () => JSON.parse(localStorage.getItem('session') || 'null'),
  set: (value) => localStorage.setItem('session', JSON.stringify(value)),
  clear: () => localStorage.removeItem('session'),
}

export async function api(path, method = 'GET', body) {
  const token = session.get()?.token
  const response = await fetch(`/api${path}`, {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(token && { Authorization: `Bearer ${token}` }),
    },
    body: body && JSON.stringify(body),
  })
  if (response.status === 401 && token) {
    session.clear()
    window.location.reload()
  }
  const data = response.status === 204 ? null : await response.json().catch(() => null)
  if (!response.ok) throw new Error(data?.detail || 'Request failed. Is the backend running?')
  return data
}

export const money = (n) => `₹${n.toLocaleString('en-IN')}`
export const when = (iso) =>
  new Date(iso).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })
