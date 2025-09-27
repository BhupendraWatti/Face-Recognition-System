"use client"

import { useRef, useState } from "react"
import { Button } from "@/components/ui/button"
import { apiFetch, API_BASE } from "@/lib/api"
import { useToast } from "@/hooks/use-toast"

export default function FacePage() {
  const videoRef = useRef<HTMLVideoElement | null>(null)
  const { toast } = useToast()
  const [running, setRunning] = useState(false)

  async function start() {
    try {
      await apiFetch("/face/start", { method: "POST" })
      setRunning(true)
      toast({ title: "Face recognition started" })
      if (videoRef.current) {
        videoRef.current.src = `${API_BASE}/face/stream`
        videoRef.current.crossOrigin = "anonymous"
        videoRef.current.play().catch(() => {})
      }
    } catch (e: any) {
      toast({ title: "Failed to start", description: e.message, variant: "destructive" })
    }
  }

  async function stop() {
    try {
      await apiFetch("/face/stop", { method: "POST" })
      setRunning(false)
      toast({ title: "Stopped" })
      if (videoRef.current) {
        videoRef.current.pause()
        videoRef.current.src = ""
      }
    } catch (e: any) {
      toast({ title: "Failed to stop", description: e.message, variant: "destructive" })
    }
  }

  return (
    <section className="space-y-6">
      <header>
        <h1 className="text-2xl font-semibold">Face Recognition</h1>
        <p className="text-sm text-muted-foreground">Connects to your FastAPI service</p>
      </header>

      <div className="grid gap-4 md:grid-cols-[1fr_320px]">
        <div className="rounded-2xl border bg-card p-4">
          <video
            ref={videoRef}
            className="aspect-video w-full rounded-lg bg-black"
            controls={false}
            autoPlay
            muted
            playsInline
          />
        </div>
        <div className="rounded-2xl border bg-card p-4">
          <div className="space-y-3">
            <Button onClick={start} disabled={running} className="w-full bg-emerald-600 hover:bg-emerald-700">
              Start
            </Button>
            <Button onClick={stop} disabled={!running} variant="destructive" className="w-full">
              Stop
            </Button>
          </div>
        </div>
      </div>
    </section>
  )
}
