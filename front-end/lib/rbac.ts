export type Role = "admin" | "faculty" | "student"

export const RoutePermissions: Record<string, { label: string; roles: Role[]; icon?: string }> = {
  "/dashboard": { label: "Overview", roles: ["admin", "faculty", "student"] },
  "/students": { label: "Student Management", roles: ["admin", "faculty"] },
  "/attendance": { label: "Attendance Panel", roles: ["admin", "faculty"] },
  "/export": { label: "Export Data", roles: ["admin"] },
  "/face": { label: "Face Recognition", roles: ["admin", "faculty"] },
  "/analytics": { label: "Analytics", roles: ["admin"] },
  "/users": { label: "User Management", roles: ["admin"] },
}
