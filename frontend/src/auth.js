import axios from 'axios'

export async function login(username, password) {
  const { data } = await axios.post('/api/v1/auth/token/', { username, password })
  localStorage.setItem('access', data.access)
  localStorage.setItem('refresh', data.refresh)
}

export function logout() {
  localStorage.removeItem('access')
  localStorage.removeItem('refresh')
}

export function isAuthenticated() {
  return !!localStorage.getItem('access')
}
