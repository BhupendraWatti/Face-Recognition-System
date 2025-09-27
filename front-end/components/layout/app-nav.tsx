"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { RoutePermissions } from "@/lib/rbac"
import { useAuth } from "@/context/auth-context"
import { cn } from "@/lib/utils"

export function AppSidebar() {
  const pathname = usePathname()
  const { user } = useAuth()
  const role = user?.role

  return (
    <aside className="hidden md:block md:w-60 border-r bg-background">
      <nav className="p-3">
        <ul className="space-y-1">
          {Object.entries(RoutePermissions).map(([href, meta]) => {
            const allowed = role ? meta.roles.includes(role) : false
            if (!allowed) return null
            const active = pathname.startsWith(href)
            return (
              <li key={href}>
                <Link
                  href={href}
                  className={cn(
                    "block rounded-md px-3 py-2 text-sm",
                    active ? "bg-primary text-primary-foreground" : "hover:bg-muted",
                  )}
                >
                  {meta.label}
                </Link>
              </li>
            )
          })}
        </ul>
      </nav>
    </aside>
  )
}
