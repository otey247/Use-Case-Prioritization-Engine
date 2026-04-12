import { useSuspenseQuery } from "@tanstack/react-query"
import { createFileRoute } from "@tanstack/react-router"
import { Lightbulb } from "lucide-react"
import { Suspense } from "react"

import { UseCasesService } from "@/client"
import { DataTable } from "@/components/Common/DataTable"
import PendingUseCases from "@/components/Pending/PendingUseCases"
import AddUseCase from "@/components/UseCases/AddUseCase"
import { columns } from "@/components/UseCases/columns"

function getUseCasesQueryOptions() {
  return {
    queryFn: () => UseCasesService.readUseCases({ skip: 0, limit: 100 }),
    queryKey: ["use-cases"],
  }
}

export const Route = createFileRoute("/_layout/use-cases")({
  component: UseCases,
  head: () => ({
    meta: [
      {
        title: "Use Cases - AI Prioritization Engine",
      },
    ],
  }),
})

function UseCasesTableContent() {
  const { data: useCases } = useSuspenseQuery(getUseCasesQueryOptions())

  if (useCases.data.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center text-center py-12">
        <div className="rounded-full bg-muted p-4 mb-4">
          <Lightbulb className="h-8 w-8 text-muted-foreground" />
        </div>
        <h3 className="text-lg font-semibold">No use cases yet</h3>
        <p className="text-muted-foreground">
          Submit a new AI use case idea to get started
        </p>
      </div>
    )
  }

  return <DataTable columns={columns} data={useCases.data} />
}

function UseCasesTable() {
  return (
    <Suspense fallback={<PendingUseCases />}>
      <UseCasesTableContent />
    </Suspense>
  )
}

function UseCases() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Use Cases</h1>
          <p className="text-muted-foreground">
            Submit and prioritize AI use case ideas
          </p>
        </div>
        <AddUseCase />
      </div>
      <UseCasesTable />
    </div>
  )
}
