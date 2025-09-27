"use client"

export default function AttendancePage() {
  return (
    <section className="space-y-4">
      <h1 className="text-2xl font-semibold">Attendance Panel</h1>
      <p className="text-sm text-muted-foreground">Track and manage student attendance.</p>
      <div className="rounded-2xl border bg-card p-6">
        <p className="text-muted-foreground">
          Connect this page to your FastAPI endpoints like /attendance/today, /attendance/mark, /attendance/report.
        </p>
      </div>
    </section>
  )
}
