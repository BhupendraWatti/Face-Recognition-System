"use client"

import type React from "react"

import { useState } from "react"
import Link from "next/link"
import { useAuth } from "@/context/auth-context"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { useToast } from "@/hooks/use-toast"
import { useRouter } from "next/navigation"

export default function LoginPage() {
  const { login } = useAuth()
  const router = useRouter()
  const { toast } = useToast()
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [loading, setLoading] = useState(false)

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault()
    setLoading(true)
    try {
      const result = await login({ email, password })
      if (result.ok) {
        router.push("/dashboard")
      } else if (result.requiresOtp) {
        router.push("/otp")
      } else {
        // keep user on page; toast already shown by AuthProvider
      }
    } catch (e: any) {
      // Shouldn't throw now, but keep a safe toast
      toast({ title: "Sign in failed", description: e?.message || "Please try again.", variant: "destructive" })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="mx-auto flex min-h-dvh max-w-md flex-col justify-center gap-6 p-6">
      <div>
        <h1 className="text-2xl font-semibold text-balance">Welcome to Sarthak+ Suite</h1>
        <p className="text-sm text-muted-foreground">Sign in to continue.</p>
      </div>

      <form onSubmit={onSubmit} className="space-y-4 rounded-lg border bg-card p-6">
        <div className="space-y-2">
          <Label htmlFor="email">Email</Label>
          <Input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        </div>
        <div className="space-y-2">
          <Label htmlFor="password">Password</Label>
          <Input
            id="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </div>
        <Button type="submit" disabled={loading} className="w-full">
          {loading ? "Signing in..." : "Sign in"}
        </Button>
        <div className="flex items-center justify-between text-sm">
          <Link href="/register" className="text-primary underline-offset-4 hover:underline">
            Create account
          </Link>
          <Link href="/otp" className="text-muted-foreground underline-offset-4 hover:underline">
            Verify OTP
          </Link>
        </div>
      </form>
    </div>
  )
}
