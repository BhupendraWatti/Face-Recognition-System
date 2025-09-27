"use client"

import type React from "react"
import { createContext, useCallback, useContext, useMemo, useState } from "react"
import useSWR from "swr"
import { apiFetch } from "@/lib/api"
import type { Role } from "@/lib/rbac"
import { useToast } from "@/hooks/use-toast"

type User = {
  id: string
  email: string
  name?: string
  role: Role
}

type AuthContextType = {
  user: User | null
  loading: boolean
  login: (payload: { email: string; password: string }) => Promise<{ ok: boolean; requiresOtp?: boolean }>
  register: (payload: { name: string; email: string; password: string; role?: Role }) => Promise<boolean>
  verifyOtp: (payload: { email: string; code: string }) => Promise<boolean>
  logout: () => void
}

const AuthContext = createContext<AuthContextType | null>(null)

export const AuthProvider = ({ children }: { children: React.ReactNode }) => {
  const { toast } = useToast()
  const [tokenReady, setTokenReady] = useState<boolean>(true)

  const fetcher = useCallback(async () => {
    if (!tokenReady) return null
    const token = typeof window !== "undefined" ? localStorage.getItem("access_token") : null
    if (!token) return null
    try {
      return await apiFetch<User>("/auth/me")
    } catch {
      return null
    }
  }, [tokenReady])

  const { data: user, isLoading, mutate } = useSWR<User | null>("/auth/me", fetcher)

  const login = useCallback(
    async (payload: { email: string; password: string }) => {
      try {
        const res = await apiFetch<{ access_token?: string; requires_otp?: boolean }>("/auth/login", {
          method: "POST",
          body: JSON.stringify(payload),
          auth: false,
        })
        if (res.requires_otp) {
          toast({ title: "OTP sent", description: "Check your email for the verification code." })
          return { ok: false, requiresOtp: true }
        }
        if (res.access_token) {
          localStorage.setItem("access_token", res.access_token)
          setTokenReady(true)
          await mutate()
          toast({ title: "Welcome back!" })
          return { ok: true }
        }
        toast({ title: "Login failed", description: "Unexpected response from server.", variant: "destructive" })
        return { ok: false }
      } catch (e: any) {
        toast({ title: "Login failed", description: e.message, variant: "destructive" })
        return { ok: false }
      }
    },
    [mutate, toast],
  )

  const register = useCallback(
    async (payload: { name: string; email: string; password: string; role?: Role }) => {
      try {
        await apiFetch("/auth/register", {
          method: "POST",
          body: JSON.stringify(payload),
          auth: false,
        })
        toast({ title: "Account created", description: "Please verify with OTP if required." })
        return true
      } catch (e: any) {
        toast({ title: "Registration failed", description: e.message, variant: "destructive" })
        return false
      }
    },
    [toast],
  )

  const verifyOtp = useCallback(
    async (payload: { email: string; code: string }) => {
      try {
        const res = await apiFetch<{ access_token: string }>("/auth/verify-otp", {
          method: "POST",
          body: JSON.stringify(payload),
          auth: false,
        })
        localStorage.setItem("access_token", res.access_token)
        setTokenReady(true)
        await mutate()
        toast({ title: "Verified", description: "OTP verification successful." })
        return true
      } catch (e: any) {
        toast({ title: "OTP failed", description: e.message, variant: "destructive" })
        return false
      }
    },
    [mutate, toast],
  )

  const logout = useCallback(() => {
    localStorage.removeItem("access_token")
    setTokenReady(true)
    mutate(null, { revalidate: false })
    toast({ title: "Signed out" })
  }, [mutate, toast])

  const value = useMemo<AuthContextType>(
    () => ({
      user: user ?? null,
      loading: isLoading,
      login,
      register,
      verifyOtp,
      logout,
    }),
    [user, isLoading, login, register, verifyOtp, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export const useAuth = () => {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error("useAuth must be used within AuthProvider")
  return ctx
}
