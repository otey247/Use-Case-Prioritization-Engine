import { useMutation, useQueryClient } from "@tanstack/react-query"
import { Sparkles } from "lucide-react"
import { useState } from "react"

import { type UseCaseScoreResult, UseCasesService } from "@/client"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { DropdownMenuItem } from "@/components/ui/dropdown-menu"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

interface ScoreUseCaseProps {
  id: string
  onSuccess: () => void
}

function RecommendationBadge({ value }: { value: string }) {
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

const ScoreUseCase = ({ id, onSuccess }: ScoreUseCaseProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const [result, setResult] = useState<UseCaseScoreResult | null>(null)
  const queryClient = useQueryClient()
  const { showErrorToast } = useCustomToast()

  const mutation = useMutation({
    mutationFn: () => UseCasesService.scoreUseCaseEndpoint({ id }),
    onSuccess: (data) => {
      setResult(data)
      setIsOpen(true)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["use-cases"] })
    },
  })

  const handleScore = () => {
    mutation.mutate()
  }

  const handleClose = () => {
    setIsOpen(false)
    onSuccess()
  }

  return (
    <>
      <DropdownMenuItem
        onSelect={(e) => e.preventDefault()}
        onClick={handleScore}
        disabled={mutation.isPending}
      >
        <Sparkles />
        {mutation.isPending ? "Scoring..." : "Score"}
      </DropdownMenuItem>

      <Dialog open={isOpen} onOpenChange={setIsOpen}>
        <DialogContent className="sm:max-w-2xl max-h-[90vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Score Result</DialogTitle>
            <DialogDescription>
              AI prioritization scoring result for this use case.
            </DialogDescription>
          </DialogHeader>

          {result && (
            <div className="space-y-4 py-2">
              <div className="flex items-center gap-4">
                <div>
                  <p className="text-sm text-muted-foreground">Total Score</p>
                  <p className="text-2xl font-bold">
                    {result.total_score.toFixed(2)}
                    <span className="text-base font-normal text-muted-foreground">
                      /5.0
                    </span>
                  </p>
                </div>
                <div>
                  <p className="text-sm text-muted-foreground">
                    Recommendation
                  </p>
                  <RecommendationBadge value={result.recommendation} />
                </div>
              </div>

              <div>
                <p className="text-sm font-semibold mb-1">Rationale</p>
                <p className="text-sm text-muted-foreground">
                  {result.rationale}
                </p>
              </div>

              {Object.keys(result.dimension_scores).length > 0 && (
                <div>
                  <p className="text-sm font-semibold mb-2">Dimension Scores</p>
                  <div className="grid grid-cols-2 gap-2">
                    {Object.entries(result.dimension_scores).map(
                      ([dim, score]) => (
                        <div
                          key={dim}
                          className="flex justify-between items-center rounded-md border px-3 py-2"
                        >
                          <span className="text-sm capitalize">
                            {dim.replace(/_/g, " ")}
                          </span>
                          <span className="text-sm font-medium">
                            {(score as number).toFixed(2)}
                          </span>
                        </div>
                      ),
                    )}
                  </div>
                </div>
              )}

              {result.strengths.length > 0 && (
                <div>
                  <p className="text-sm font-semibold mb-1">Strengths</p>
                  <ul className="list-disc list-inside space-y-1">
                    {result.strengths.map((s, i) => (
                      <li key={i} className="text-sm text-muted-foreground">
                        {s}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {result.blockers.length > 0 && (
                <div>
                  <p className="text-sm font-semibold mb-1">Blockers</p>
                  <ul className="list-disc list-inside space-y-1">
                    {result.blockers.map((b, i) => (
                      <li key={i} className="text-sm text-muted-foreground">
                        {b}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {result.next_actions.length > 0 && (
                <div>
                  <p className="text-sm font-semibold mb-1">Next Actions</p>
                  <ul className="list-disc list-inside space-y-1">
                    {result.next_actions.map((a, i) => (
                      <li key={i} className="text-sm text-muted-foreground">
                        {a}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          <DialogFooter>
            <DialogClose asChild>
              <Button variant="outline" onClick={handleClose}>
                Close
              </Button>
            </DialogClose>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  )
}

export default ScoreUseCase
