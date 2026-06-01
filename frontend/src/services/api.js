import { auth } from '../lib/store.svelte.js'

const BASE = '/api'

function headers(isFormData = false) {
  const h = {}
  if (auth.token) h['Authorization'] = `Bearer ${auth.token}`
  if (!isFormData) h['Content-Type'] = 'application/json'
  return h
}

async function request(method, path, body = null, isFormData = false) {
  const opts = { method, headers: headers(isFormData) }
  if (body) opts.body = isFormData ? body : JSON.stringify(body)

  const res = await fetch(`${BASE}${path}`, opts)

  if (res.status === 401) {
    // Session expired — log out and redirect automatically
    auth.logout()
    location.hash = 'login'
    throw Object.assign(new Error('Sesión expirada. Inicia sesión de nuevo.'), { status: 401 })
  }

  if (res.status === 403) {
    throw Object.assign(new Error('No tienes permisos para realizar esta acción.'), { status: 403 })
  }

  if (res.status >= 500) {
    throw Object.assign(new Error('Error del servidor. Inténtalo más tarde.'), { status: res.status })
  }

  if (!res.ok) {
    const data = await res.json().catch(() => ({}))
    throw new Error(data.error || data.message || 'Error en la petición')
  }

  return res.json()
}

export const authApi = {
  login: (username, password) => request('POST', '/login', { username, password }),
  register: (username, password) => request('POST', '/register', { username, password })
}

export const productsApi = {
  getAll: (name) => request('GET', name ? `/productos?name=${encodeURIComponent(name)}` : '/productos'),
  create: (formData) => request('POST', '/productos', formData, true),
  update: (id, data) => request('PUT', `/productos/${id}`, data),
  delete: (id) => request('DELETE', `/productos/${id}`)
}

export const usersApi = {
  getAll: () => request('GET', '/users'),
  create: (data) => request('POST', '/users', data),
  update: (id, data) => request('PUT', `/users/${id}`, data),
  delete: (id) => request('DELETE', `/users/${id}`)
}
