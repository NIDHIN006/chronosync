import axios from 'axios'

export const API_BASE = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'

export function authHeaders() {
  const token = localStorage.getItem('token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

export async function register(email: string, password: string, fullName?: string) {
  const url = `${API_BASE}/auth/register?email=${encodeURIComponent(email)}&password=${encodeURIComponent(password)}${fullName ? `&full_name=${encodeURIComponent(fullName)}` : ''}`
  const { data } = await axios.post(url)
  return data
}

export async function login(email: string, password: string) {
  const { data } = await axios.post(`${API_BASE}/auth/token`, new URLSearchParams({ username: email, password }), {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
  })
  return data as { access_token: string; token_type: string }
}

export async function me() {
  const { data } = await axios.get(`${API_BASE}/users/me`, { headers: authHeaders() })
  return data
}

export async function sleepAnalyze(signal: number[]) {
  const { data } = await axios.post(`${API_BASE}/sleep/analyze`, signal, { headers: { ...authHeaders(), 'Content-Type': 'application/json' } })
  return data
}

export async function emotionAnalyze(windowSamples: number[][]) {
  const { data } = await axios.post(`${API_BASE}/emotion/analyze`, windowSamples, { headers: { ...authHeaders(), 'Content-Type': 'application/json' } })
  return data
}

export async function circadianAnalyze(timestamps: string[], activity: number[]) {
  const { data } = await axios.post(`${API_BASE}/circadian/analyze`, { timestamps, activity }, { headers: { ...authHeaders(), 'Content-Type': 'application/json' } })
  return data
}

export async function generatePlan() {
  const { data } = await axios.post(`${API_BASE}/plans/generate`, {}, { headers: authHeaders() })
  return data
}

export async function generateRecommendations() {
  const { data } = await axios.post(`${API_BASE}/recommendations/generate`, {}, { headers: authHeaders() })
  return data
}

export async function progressHistory() {
  const { data } = await axios.get(`${API_BASE}/progress/history`, { headers: authHeaders() })
  return data as { records: Array<{ date: string; sleep_score?: number; emotion?: string; chronotype?: string }> }
}

export async function uploadEdf(file: File) {
  const form = new FormData()
  form.append('file', file)
  const { data } = await axios.post(`${API_BASE}/sleep/analyze_edf`, form, {
    headers: { ...authHeaders(), 'Content-Type': 'multipart/form-data' },
  })
  return data
}


