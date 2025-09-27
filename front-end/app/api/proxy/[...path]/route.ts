import type { NextRequest } from "next/server"

const UPSTREAM_BASE = process.env.API_BASE_URL || process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000"

async function handler(req: NextRequest, ctx: { params: { path?: string[] } }) {
  const segments = ctx.params.path || []
  const path = segments.join("/")
  const qs = req.nextUrl.search || ""
  const targetUrl = `${UPSTREAM_BASE}/${path}${qs}`

  const headers = new Headers(req.headers)
  // remove hop-by-hop / unwanted headers; upstream will set its own
  headers.delete("host")
  headers.delete("content-length")
  headers.delete("accept-encoding")
  headers.set("origin", new URL(UPSTREAM_BASE).origin)

  let body: BodyInit | undefined
  const method = req.method.toUpperCase()
  if (!["GET", "HEAD"].includes(method)) {
    // pass through raw body
    const text = await req.text()
    body = text
  }

  try {
    const upstream = await fetch(targetUrl, {
      method,
      headers,
      body,
      // no need for credentials here; server-to-server
    })

    const respHeaders = new Headers(upstream.headers)
    // strip upstream CORS so same-origin responses are clean
    respHeaders.delete("access-control-allow-origin")
    respHeaders.delete("access-control-allow-credentials")
    respHeaders.delete("access-control-allow-headers")
    respHeaders.delete("access-control-allow-methods")

    const data = await upstream.arrayBuffer()
    return new Response(data, { status: upstream.status, headers: respHeaders })
  } catch (e: any) {
    const detail = `Proxy could not reach upstream: ${UPSTREAM_BASE}. ${e?.message || ""}`.trim()
    return new Response(JSON.stringify({ detail }), {
      status: 502,
      headers: { "content-type": "application/json" },
    })
  }
}

export async function GET(req: NextRequest, ctx: { params: { path?: string[] } }) {
  return handler(req, ctx)
}
export async function POST(req: NextRequest, ctx: { params: { path?: string[] } }) {
  return handler(req, ctx)
}
export async function PUT(req: NextRequest, ctx: { params: { path?: string[] } }) {
  return handler(req, ctx)
}
export async function PATCH(req: NextRequest, ctx: { params: { path?: string[] } }) {
  return handler(req, ctx)
}
export async function DELETE(req: NextRequest, ctx: { params: { path?: string[] } }) {
  return handler(req, ctx)
}
export async function OPTIONS(req: NextRequest, ctx: { params: { path?: string[] } }) {
  return handler(req, ctx)
}
