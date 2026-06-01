// Global reactive state using Svelte 5 runes

function createAuth() {
  let token = $state(localStorage.getItem('token') || null)
  let user = $state(JSON.parse(localStorage.getItem('user') || 'null'))

  return {
    get token() { return token },
    get user() { return user },
    login(newToken, newUser) {
      token = newToken
      user = newUser
      localStorage.setItem('token', newToken)
      localStorage.setItem('user', JSON.stringify(newUser))
    },
    logout() {
      token = null
      user = null
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    }
  }
}

export const auth = createAuth()

// Toast notifications
let toasts = $state([])
let nextId = 0

export const toastStore = {
  get list() { return toasts },
  add(type, message, duration = 3500) {
    const id = nextId++
    toasts.push({ id, type, message })
    setTimeout(() => {
      toasts = toasts.filter(t => t.id !== id)
    }, duration)
  },
  remove(id) {
    toasts = toasts.filter(t => t.id !== id)
  }
}
