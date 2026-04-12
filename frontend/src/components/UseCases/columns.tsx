import type { ColumnDef } from "@tanstack/react-table"

import type { UseCasePublic } from "@/client"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import { UseCaseActionsMenu } from "./UseCaseActionsMenu"

function StatusBadge({ status }: { status: string }) {
  const statusMap: Record<string, string> = {
    draft:
      "bg-gray-100 text-gray-700 border-gray-200 dark:bg-gray-800 dark:text-gray-300",
    submitted:
      "bg-blue-100 text-blue-700 border-blue-200 dark:bg-blue-900/30 dark:text-blue-400",
    under_review:
      "bg-purple-100 text-purple-700 border-purple-200 dark:bg-purple-900/30 dark:text-purple-400",
    pilot:
      "bg-green-100 text-green-700 border-green-200 dark:bg-green-900/30 dark:text-green-400",
    incubating:
      "bg-yellow-100 text-yellow-700 border-yellow-200 dark:bg-yellow-900/30 dark:text-yellow-400",
    deferred:
      "bg-red-100 text-red-700 border-red-200 dark:bg-red-900/30 dark:text-red-400",
    archived:
      "bg-gray-100 text-gray-500 border-gray-200 dark:bg-gray-800 dark:text-gray-500",
  }

  return (
    <Badge
      variant="outline"
      className={cn(statusMap[status] ?? statusMap.draft)}
    >
      {status.replace(/_/g, " ")}
    </Badge>
  )
}

function RecommendationBadge({ value }: { value: string | null | undefined }) {
  if (!value)
    return <span className="text-muted-foreground text-sm italic">—</span>

  if (value === "pilot") {
    return (
      <Badge className="bg-green-100 text-green-800 border-green-200 dark:bg-green-900/30 dark:text-green-400">
        Pilot
      </Badge>
    )
  }
  if (value === "incubate") {
    return (
      <Badge className="bg-yellow-100 text-yellow-800 border-yellow-200 dark:bg-yellow-900/30 dark:text-yellow-400">
        Incubate
      </Badge>
    )
  }
  return (
    <Badge className="bg-red-100 text-red-800 border-red-200 dark:bg-red-900/30 dark:text-red-400">
      Defer
    </Badge>
  )
}

export const columns: ColumnDef<UseCasePublic>[] = [
  {
    accessorKey: "title",
    header: "Title",
    cell: ({ row }) => (
      <span className="font-medium">{row.original.title}</span>
    ),
  },
  {
    accessorKey: "business_unit",
    header: "Business Unit",
    cell: ({ row }) => (
      <span className="text-muted-foreground">
        {row.original.business_unit ?? "—"}
      </span>
    ),
  },
  {
    accessorKey: "domain",
    header: "Domain",
    cell: ({ row }) => (
      <span className="text-muted-foreground">
        {row.original.domain ?? "—"}
      </span>
    ),
  },
  {
    accessorKey: "status",
    header: "Status",
    cell: ({ row }) => <StatusBadge status={row.original.status} />,
  },
  {
    accessorKey: "total_score",
    header: "Score",
    cell: ({ row }) => {
      const score = row.original.total_score
      if (score == null) {
        return (
          <span className="text-muted-foreground text-sm italic">
            Not scored
          </span>
        )
      }
      return (
        <span className="font-medium tabular-nums">
          {score.toFixed(2)}
          <span className="text-muted-foreground font-normal">/5.0</span>
        </span>
      )
    },
  },
  {
    accessorKey: "recommendation",
    header: "Recommendation",
    cell: ({ row }) => (
      <RecommendationBadge value={row.original.recommendation} />
    ),
  },
  {
    id: "actions",
    header: () => <span className="sr-only">Actions</span>,
    cell: ({ row }) => (
      <div className="flex justify-end">
        <UseCaseActionsMenu useCase={row.original} />
      </div>
    ),
  },
]
