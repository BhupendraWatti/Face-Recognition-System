"use client"

import { useEffect, useState } from "react"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Button } from "@/components/ui/button"
import { apiFetch } from "@/lib/api"

type Student = {
  id: string
  student_id: string
  name: string
  email: string
  department?: string
  status?: "Active" | "Graduated"
}

export function StudentSearch() {
  const [by, setBy] = useState("name")
  const [term, setTerm] = useState("")
  const [data, setData] = useState<Student[]>([])
  const [loading, setLoading] = useState(false)

  async function search() {
    setLoading(true)
    try {
      const res = await apiFetch<Student[]>(
        `/students/search?by=${encodeURIComponent(by)}&q=${encodeURIComponent(term)}`,
      )
      setData(res)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    // initial example data
    ;(async () => {
      try {
        const res = await apiFetch<Student[]>("/students?limit=10")
        setData(res)
      } catch {}
    })()
  }, [])

  return (
    <div className="space-y-4 rounded-2xl border bg-card p-6">
      <h2 className="text-lg font-semibold">Search Student</h2>
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="space-y-2">
          <Label>Search By</Label>
          <Select value={by} onValueChange={setBy}>
            <SelectTrigger>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="name">Name</SelectItem>
              <SelectItem value="email">Email</SelectItem>
              <SelectItem value="student_id">Student ID</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div className="space-y-2">
          <Label>Search Term</Label>
          <Input value={term} onChange={(e) => setTerm(e.target.value)} placeholder="Enter value to search" />
        </div>
        <div className="sm:col-span-2 flex gap-2">
          <Button onClick={search} disabled={loading} className="bg-emerald-600 hover:bg-emerald-700">
            {loading ? "Searching..." : "Search"}
          </Button>
          <Button
            variant="secondary"
            onClick={() => {
              setTerm("")
              setBy("name")
              search()
            }}
          >
            Show All
          </Button>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full text-sm">
          <thead>
            <tr className="text-left">
              <th className="px-4 py-2">ID</th>
              <th className="px-4 py-2">Name</th>
              <th className="px-4 py-2">Email</th>
              <th className="px-4 py-2">Department</th>
              <th className="px-4 py-2">Status</th>
            </tr>
          </thead>
          <tbody>
            {data.map((s) => (
              <tr key={s.id} className="border-t">
                <td className="px-4 py-2 font-medium">{s.student_id}</td>
                <td className="px-4 py-2">{s.name}</td>
                <td className="px-4 py-2">{s.email}</td>
                <td className="px-4 py-2">{s.department || "-"}</td>
                <td className="px-4 py-2">
                  <span
                    className={`rounded-full px-2 py-1 text-xs ${
                      s.status === "Active" ? "bg-emerald-100 text-emerald-700" : "bg-blue-100 text-blue-700"
                    }`}
                  >
                    {s.status || "—"}
                  </span>
                </td>
              </tr>
            ))}
            {data.length === 0 && (
              <tr>
                <td className="px-4 py-6 text-muted-foreground" colSpan={5}>
                  No results
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  )
}
