export const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000"

type FetchOptions = RequestInit & { auth?: boolean; timeoutMs?: number }

function buildClientUrl(path: string) {
  // Always go through our same-origin proxy to avoid CORS issues.
  const p = path.startsWith("/") ? path : `/${path}`
  return `/api/proxy${p}`
}

export async function apiFetch<T>(
  path: string,
  { auth = true, headers, timeoutMs = 12000, signal, ...opts }: FetchOptions = {},
): Promise<T> {
  const url = buildClientUrl(path)
  const token = typeof window !== "undefined" ? localStorage.getItem("access_token") : null

  const controller = new AbortController()
  const id = setTimeout(() => controller.abort(), timeoutMs)

  try {
    const res = await fetch(url, {
      ...opts,
      headers: {
        Accept: "application/json",
        "Content-Type": "application/json",
        ...(auth && token ? { Authorization: `Bearer ${token}` } : {}),
        ...(headers || {}),
      },
      signal: signal ?? controller.signal,
    })

    if (!res.ok) {
      let message = `Request failed (${res.status})`
      try {
        const err = await res.json()
        message = err?.detail || err?.message || message
      } catch {}
      console.error("[v0] apiFetch error:", { url, status: res.status, message })
      throw new Error(message)
    }

    return res.json()
  } catch (err: any) {
    const hint =
      "Network error. Ensure API_BASE_URL (or NEXT_PUBLIC_API_BASE_URL) is set and FastAPI allows this origin."
    console.error("[v0] apiFetch failed:", { url, error: err?.message, hint })
    throw new Error(`${err?.message || "Failed to fetch"} — ${hint}`)
  } finally {
    clearTimeout(id)
  }
}
