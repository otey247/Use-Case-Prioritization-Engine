import { createFileRoute } from "@tanstack/react-router"

import useAuth from "@/hooks/useAuth"

export const Route = createFileRoute("/_layout/")({
  component: Dashboard,
  head: () => ({
    meta: [
      {
        title: "Dashboard - AI Use Case Prioritization Engine",
      },
    ],
  }),
})

function Dashboard() {
  const { user: currentUser } = useAuth()

  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="text-2xl truncate max-w-sm">
          Hi, {currentUser?.full_name || currentUser?.email} 👋
        </h1>
        <p className="text-muted-foreground">
          Welcome to the AI Use Case Prioritization Engine
        </p>
      </div>
      <p className="text-sm text-muted-foreground max-w-prose">
        Submit AI use case ideas, score them across key dimensions—value,
        feasibility, data readiness, risk, and strategic fit—and receive
        data-driven prioritization recommendations to focus your AI investments
        where they matter most.
      </p>
    </div>
  )
}
