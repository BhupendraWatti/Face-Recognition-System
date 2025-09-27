"use client"

import Link from "next/link"

const tiles = [
  {
    href: "/students",
    title: "Student Management",
    desc: "Add, edit, and manage student records",
    color: "bg-emerald-600",
  },
  {
    href: "/attendance",
    title: "Attendance Panel",
    desc: "Track and manage student attendance",
    color: "bg-amber-500",
  },
  { href: "/export", title: "Export Data", desc: "Generate and export system reports", color: "bg-yellow-600" },
  { href: "/face", title: "Face Recognition", desc: "Manage facial recognition system", color: "bg-orange-600" },
  { href: "/analytics", title: "Analytics", desc: "View system analytics and insights", color: "bg-indigo-600" },
  { href: "/users", title: "User Management", desc: "Manage users and permissions", color: "bg-slate-800" },
]

export default function DashboardPage() {
  return (
    <section className="space-y-6">
      <header className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-balance">Administration Panel</h1>
          <p className="text-sm text-muted-foreground">Student Management System</p>
        </div>
      </header>

      <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {tiles.map((t) => (
          <Link
            key={t.href}
            href={t.href}
            className="group rounded-2xl border bg-card p-6 shadow-sm transition hover:shadow-md"
          >
            <div
              className={`mb-4 inline-flex h-12 w-12 items-center justify-center rounded-full ${t.color} text-white`}
            >
              {/* icon placeholder */}
              <span className="text-xl">•</span>
            </div>
            <h3 className="text-lg font-semibold">{t.title}</h3>
            <p className="text-sm text-muted-foreground">{t.desc}</p>
          </Link>
        ))}
      </div>
    </section>
  )
}
