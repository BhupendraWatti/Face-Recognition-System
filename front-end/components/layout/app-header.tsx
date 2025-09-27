"use client"

import Link from "next/link"
import { useAuth } from "@/context/auth-context"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"

export function AppHeader() {
  const { user, logout } = useAuth()

  return (
    <header className="w-full border-b bg-card">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
        <Link href="/dashboard" className="flex items-center gap-3">
          {/* Replace with your actual logo */}
          <div className={cn("h-9 w-9 rounded-md bg-primary")} aria-hidden />
          <span className="text-lg font-semibold tracking-tight text-pretty">Sarthak+ Student Suite</span>
        </Link>

        <div className="flex items-center gap-2">
          {user && <span className="text-sm text-muted-foreground">Role: {user.role}</span>}
          {user ? (
            <Button variant="secondary" onClick={logout}>
              Sign out
            </Button>
          ) : (
            <Link href="/login">
              <Button>Sign in</Button>
            </Link>
          )}
        </div>
      </div>
    </header>
  )
}
