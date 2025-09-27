import type { ReactNode } from "react"
import { AppHeader } from "@/components/layout/app-header"
import { AppSidebar } from "@/components/layout/app-nav"

export default function AppLayout({ children }: { children: ReactNode }) {
  // Note: this is a server component layout; guard rendering in pages
  return (
    <div className="min-h-dvh bg-background">
      <AppHeader />
      <div className="mx-auto grid max-w-7xl grid-cols-1 md:grid-cols-[240px_1fr]">
        <AppSidebar />
        <main className="p-4">{children}</main>
      </div>
    </div>
  )
}
