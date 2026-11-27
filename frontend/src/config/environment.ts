// Public runtime configuration only. Never place secrets (API keys, tokens) here —
// this module is bundled into client-side JavaScript and is fully visible to users.

const rawBaseUrl = import.meta.env.VITE_API_BASE_URL as string | undefined
const defaultBaseUrl =
  typeof window !== 'undefined' && window.location?.origin
    ? window.location.origin
    : 'http://127.0.0.1:8000'

export const env = {
  /** Base URL of the backend API. Empty string means "no backend configured". */
  apiBaseUrl: (rawBaseUrl ?? defaultBaseUrl).trim().replace(/\/$/, ''),
  demoMode: false,
} as const
