import { EllipsisVertical } from "lucide-react"
import { useState } from "react"

import type { UseCasePublic } from "@/client"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import DeleteUseCase from "./DeleteUseCase"
import ScoreUseCase from "./ScoreUseCase"

interface UseCaseActionsMenuProps {
  useCase: UseCasePublic
}

export const UseCaseActionsMenu = ({ useCase }: UseCaseActionsMenuProps) => {
  const [open, setOpen] = useState(false)

  return (
    <DropdownMenu open={open} onOpenChange={setOpen}>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon">
          <EllipsisVertical />
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end">
        <ScoreUseCase id={useCase.id} onSuccess={() => setOpen(false)} />
        <DeleteUseCase id={useCase.id} onSuccess={() => setOpen(false)} />
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
