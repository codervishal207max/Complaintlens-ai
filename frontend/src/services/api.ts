import axios from 'axios'
import { getFirebaseAuth, isFirebaseConfigured } from '../auth/firebase'

export const api = axios.create({
  baseURL: `${import.meta.env.VITE_API_URL ?? 'http://localhost:8000'}/api/v1`,
  timeout: 120000, // dataset processing can take a while with transformer embeddings
})

api.interceptors.request.use(async (config) => {
  if (isFirebaseConfigured()) {
    const user = getFirebaseAuth().currentUser
    if (user) config.headers.Authorization = `Bearer ${await user.getIdToken()}`
  }
  return config
})
