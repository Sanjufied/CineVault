const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8080/api/v1'
const USER_KEY = 'cinevault.userId'

export function getUserId() {
  return localStorage.getItem(USER_KEY) || 'demo-user'
}

export function setUserId(userId) {
  const next = userId.trim() || 'demo-user'
  localStorage.setItem(USER_KEY, next)
  window.dispatchEvent(new Event('cinevault-user'))
  return next
}

export async function api(path, options = {}) {
  const headers = { Accept: 'application/json', ...(options.headers ?? {}) }
  if (options.body) {
    headers['Content-Type'] = 'application/json'
  }
  const response = await fetch(`${BASE_URL}${path}`, { ...options, headers })
  if (response.status === 204) {
    return null
  }
  const body = await response.json().catch(() => null)
  if (!response.ok) {
    const error = new Error(body?.message || response.statusText)
    error.status = response.status
    error.body = body
    throw error
  }
  return body
}

export const GENRES = [
  'Action',
  'Adventure',
  'Animation',
  'Biography',
  'Comedy',
  'Crime',
  'Documentary',
  'Drama',
  'Family',
  'Fantasy',
  'Film-Noir',
  'Game-Show',
  'History',
  'Horror',
  'Music',
  'Musical',
  'Mystery',
  'News',
  'Reality-TV',
  'Romance',
  'Sci-Fi',
  'Short',
  'Sport',
  'Talk-Show',
  'Thriller',
  'War',
  'Western',
]
