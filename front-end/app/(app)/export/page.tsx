"use client"

import { Button } from "@/components/ui/button"

export default function ExportPage() {
  return (
    <section className="space-y-4">
      <h1 className="text-2xl font-semibold">Export Data</h1>
      <p className="text-sm text-muted-foreground">Generate and export system reports</p>

      <div className="grid gap-4 sm:grid-cols-2">
        <div className="rounded-2xl border bg-card p-6">
          <h3 className="font-semibold">Students CSV</h3>
          <p className="text-sm text-muted-foreground mb-3">All student records</p>
          <Button>Export CSV</Button>
        </div>
        <div className="rounded-2xl border bg-card p-6">
          <h3 className="font-semibold">Attendance PDF</h3>
          <p className="text-sm text-muted-foreground mb-3">Monthly attendance report</p>
          <Button>Export PDF</Button>
        </div>
      </div>
    </section>
  )
}
