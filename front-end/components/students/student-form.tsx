"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Textarea } from "@/components/ui/textarea"
import { useToast } from "@/hooks/use-toast"
import { apiFetch } from "@/lib/api"

export function StudentForm({ onSaved }: { onSaved?: () => void }) {
  const { toast } = useToast()
  const [loading, setLoading] = useState(false)
  const [form, setForm] = useState({
    student_id: "",
    name: "",
    email: "",
    phone: "",
    age: "",
    dob: "",
    gender: "",
    department: "",
    grade: "",
    address: "",
  })

  async function save() {
    setLoading(true)
    try {
      await apiFetch("/students", { method: "POST", body: JSON.stringify(form) })
      toast({ title: "Student saved" })
      onSaved?.()
    } catch (e: any) {
      toast({ title: "Save failed", description: e.message, variant: "destructive" })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-4 rounded-2xl border bg-card p-6">
      <h2 className="text-lg font-semibold">Student Details</h2>
      <div className="grid gap-4 md:grid-cols-2">
        <div className="space-y-2">
          <Label>Student ID</Label>
          <Input
            value={form.student_id}
            onChange={(e) => setForm({ ...form, student_id: e.target.value })}
            placeholder="Enter student ID"
          />
        </div>
        <div className="space-y-2">
          <Label>Student Name</Label>
          <Input
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
            placeholder="Enter full name"
          />
        </div>
        <div className="space-y-2">
          <Label>Student Email</Label>
          <Input
            type="email"
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
            placeholder="Enter email address"
          />
        </div>
        <div className="space-y-2">
          <Label>Student Phone</Label>
          <Input
            value={form.phone}
            onChange={(e) => setForm({ ...form, phone: e.target.value })}
            placeholder="Enter phone number"
          />
        </div>
        <div className="space-y-2">
          <Label>Student Age</Label>
          <Input value={form.age} onChange={(e) => setForm({ ...form, age: e.target.value })} placeholder="Enter age" />
        </div>
        <div className="space-y-2">
          <Label>Date of Birth</Label>
          <Input type="date" value={form.dob} onChange={(e) => setForm({ ...form, dob: e.target.value })} />
        </div>
        <div className="space-y-2">
          <Label>Student Gender</Label>
          <Select value={form.gender} onValueChange={(v) => setForm({ ...form, gender: v })}>
            <SelectTrigger>
              <SelectValue placeholder="Select Gender" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="male">Male</SelectItem>
              <SelectItem value="female">Female</SelectItem>
              <SelectItem value="other">Other</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div className="space-y-2">
          <Label>Department</Label>
          <Select value={form.department} onValueChange={(v) => setForm({ ...form, department: v })}>
            <SelectTrigger>
              <SelectValue placeholder="Select Department" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="cs">Computer Science</SelectItem>
              <SelectItem value="math">Mathematics</SelectItem>
              <SelectItem value="phy">Physics</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <div className="space-y-2">
          <Label>Grade/Year</Label>
          <Select value={form.grade} onValueChange={(v) => setForm({ ...form, grade: v })}>
            <SelectTrigger>
              <SelectValue placeholder="Select Grade" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="1st">1st</SelectItem>
              <SelectItem value="2nd">2nd</SelectItem>
              <SelectItem value="3rd">3rd</SelectItem>
              <SelectItem value="4th">4th</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      <div className="space-y-2">
        <Label>Address</Label>
        <Textarea
          value={form.address}
          onChange={(e) => setForm({ ...form, address: e.target.value })}
          placeholder="Enter full address"
        />
      </div>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Button onClick={save} disabled={loading} className="bg-emerald-600 hover:bg-emerald-700">
          Save
        </Button>
        <Button variant="secondary">Update</Button>
        <Button variant="destructive">Delete</Button>
        <Button variant="outline">Clear</Button>
        <Button className="col-span-2 sm:col-span-1 bg-amber-600 hover:bg-amber-700">Take Photo</Button>
        <Button variant="outline">Back</Button>
      </div>
    </div>
  )
}
