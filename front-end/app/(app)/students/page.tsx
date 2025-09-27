"use client"

import { StudentForm } from "@/components/students/student-form"
import { StudentSearch } from "@/components/students/student-search"
import { useAuth } from "@/context/auth-context"
import { useRouter } from "next/navigation"

export default function StudentsPage() {
  const { user, loading } = useAuth()
  const router = useRouter()

  if (!loading && (!user || (user.role !== "admin" && user.role !== "faculty"))) {
    // guard
    router.replace("/login")
    return null
  }

  return (
    <section className="space-y-4">
      <div className="flex items-end justify-between">
        <div>
          <h1 className="text-2xl font-semibold">Student Management</h1>
          <p className="text-sm text-muted-foreground">Manage student records and information</p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <StudentForm />
        <StudentSearch />
      </div>
    </section>
  )
}
