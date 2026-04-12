import { zodResolver } from "@hookform/resolvers/zod"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { Plus } from "lucide-react"
import { useState } from "react"
import { useForm } from "react-hook-form"
import { z } from "zod"

import { type UseCaseCreate, UseCasesService } from "@/client"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog"
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form"
import { Input } from "@/components/ui/input"
import { LoadingButton } from "@/components/ui/loading-button"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import useCustomToast from "@/hooks/useCustomToast"
import { handleError } from "@/utils"

const scoreOptions = ["1", "2", "3", "4", "5"] as const
const scoreFieldSchema = z.enum(scoreOptions).optional()
const scoreValueMap = {
  "1": 1,
  "2": 2,
  "3": 3,
  "4": 4,
  "5": 5,
} as const

const formSchema = z.object({
  title: z.string().min(1, { message: "Title is required" }),
  business_problem: z.string().optional(),
  proposed_solution: z.string().optional(),
  business_unit: z.string().optional(),
  domain: z.string().optional(),
  sponsor: z.string().optional(),
  intended_users: z.string().optional(),
  expected_outcomes: z.string().optional(),
  known_dependencies: z.string().optional(),
  data_needed: z.string().optional(),
  timeline_urgency: z.string().optional(),
  feasibility_score: scoreFieldSchema,
  value_score: scoreFieldSchema,
  data_readiness_score: scoreFieldSchema,
  risk_score: scoreFieldSchema,
  strategic_fit_score: scoreFieldSchema,
})

type FormData = z.infer<typeof formSchema>

const AddUseCase = () => {
  const [isOpen, setIsOpen] = useState(false)
  const queryClient = useQueryClient()
  const { showSuccessToast, showErrorToast } = useCustomToast()

  const form = useForm<FormData>({
    resolver: zodResolver(formSchema),
    mode: "onBlur",
    criteriaMode: "all",
    defaultValues: {
      title: "",
      business_problem: "",
      proposed_solution: "",
      business_unit: "",
      domain: "",
      sponsor: "",
      intended_users: "",
      expected_outcomes: "",
      known_dependencies: "",
      data_needed: "",
      timeline_urgency: "",
      feasibility_score: undefined,
      value_score: undefined,
      data_readiness_score: undefined,
      risk_score: undefined,
      strategic_fit_score: undefined,
    },
  })

  const mutation = useMutation({
    mutationFn: (data: UseCaseCreate) =>
      UseCasesService.createUseCase({ requestBody: data }),
    onSuccess: () => {
      showSuccessToast("Use case created successfully")
      form.reset()
      setIsOpen(false)
    },
    onError: handleError.bind(showErrorToast),
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ["use-cases"] })
    },
  })

  const onSubmit = (data: FormData) => {
    const toScore = (value?: keyof typeof scoreValueMap) =>
      value ? scoreValueMap[value] : null

    const payload: UseCaseCreate = {
      title: data.title,
      business_problem: data.business_problem || null,
      proposed_solution: data.proposed_solution || null,
      business_unit: data.business_unit || null,
      domain: data.domain || null,
      sponsor: data.sponsor || null,
      intended_users: data.intended_users || null,
      expected_outcomes: data.expected_outcomes || null,
      known_dependencies: data.known_dependencies || null,
      data_needed: data.data_needed || null,
      timeline_urgency: data.timeline_urgency || null,
      feasibility_score: toScore(data.feasibility_score),
      value_score: toScore(data.value_score),
      data_readiness_score: toScore(data.data_readiness_score),
      risk_score: toScore(data.risk_score),
      strategic_fit_score: toScore(data.strategic_fit_score),
    }
    mutation.mutate(payload)
  }

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogTrigger asChild>
        <Button className="my-4">
          <Plus className="mr-2" />
          Add Use Case
        </Button>
      </DialogTrigger>
      <DialogContent className="sm:max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>Add Use Case</DialogTitle>
          <DialogDescription>
            Submit a new AI use case idea for prioritization.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)}>
            <div className="grid gap-4 py-4">
              <FormField
                control={form.control}
                name="title"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>
                      Title <span className="text-destructive">*</span>
                    </FormLabel>
                    <FormControl>
                      <Input
                        placeholder="Use case title"
                        type="text"
                        {...field}
                        required
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="business_problem"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Business Problem</FormLabel>
                    <FormControl>
                      <textarea
                        className="flex min-h-[80px] w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm shadow-xs placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50 disabled:cursor-not-allowed disabled:opacity-50"
                        placeholder="Describe the business problem this use case addresses"
                        {...field}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="proposed_solution"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Proposed Solution</FormLabel>
                    <FormControl>
                      <textarea
                        className="flex min-h-[80px] w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm shadow-xs placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50 disabled:cursor-not-allowed disabled:opacity-50"
                        placeholder="Describe the proposed AI solution"
                        {...field}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <div className="grid grid-cols-2 gap-4">
                <FormField
                  control={form.control}
                  name="business_unit"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Business Unit</FormLabel>
                      <FormControl>
                        <Input
                          placeholder="e.g. Finance"
                          type="text"
                          {...field}
                        />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />

                <FormField
                  control={form.control}
                  name="domain"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Domain</FormLabel>
                      <FormControl>
                        <Input
                          placeholder="e.g. Operations"
                          type="text"
                          {...field}
                        />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <FormField
                  control={form.control}
                  name="sponsor"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Sponsor</FormLabel>
                      <FormControl>
                        <Input
                          placeholder="Sponsor name"
                          type="text"
                          {...field}
                        />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />

                <FormField
                  control={form.control}
                  name="timeline_urgency"
                  render={({ field }) => (
                    <FormItem>
                      <FormLabel>Timeline / Urgency</FormLabel>
                      <FormControl>
                        <Input
                          placeholder="e.g. Q3 2025"
                          type="text"
                          {...field}
                        />
                      </FormControl>
                      <FormMessage />
                    </FormItem>
                  )}
                />
              </div>

              <FormField
                control={form.control}
                name="intended_users"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Intended Users</FormLabel>
                    <FormControl>
                      <Input
                        placeholder="Who will use this solution?"
                        type="text"
                        {...field}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="expected_outcomes"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Expected Outcomes</FormLabel>
                    <FormControl>
                      <textarea
                        className="flex min-h-[60px] w-full rounded-md border border-input bg-transparent px-3 py-2 text-sm shadow-xs placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50 disabled:cursor-not-allowed disabled:opacity-50"
                        placeholder="What outcomes are expected?"
                        {...field}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="known_dependencies"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Known Dependencies</FormLabel>
                    <FormControl>
                      <Input
                        placeholder="Dependencies or blockers"
                        type="text"
                        {...field}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <FormField
                control={form.control}
                name="data_needed"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Data Needed</FormLabel>
                    <FormControl>
                      <Input
                        placeholder="What data is required?"
                        type="text"
                        {...field}
                      />
                    </FormControl>
                    <FormMessage />
                  </FormItem>
                )}
              />

              <p className="text-sm font-medium text-muted-foreground mt-2">
                Self-Assessment Scores (1 = Low, 5 = High)
              </p>

              <div className="grid grid-cols-2 gap-4">
                {(
                  [
                    ["feasibility_score", "Feasibility"],
                    ["value_score", "Value"],
                    ["data_readiness_score", "Data Readiness"],
                    ["risk_score", "Risk"],
                    ["strategic_fit_score", "Strategic Fit"],
                  ] as const
                ).map(([name, label]) => (
                  <FormField
                    key={name}
                    control={form.control}
                    name={name}
                    render={({ field }) => (
                      <FormItem>
                        <FormLabel>{label}</FormLabel>
                        <Select
                          onValueChange={field.onChange}
                          value={field.value}
                        >
                          <FormControl>
                            <SelectTrigger>
                              <SelectValue placeholder="Select 1-5" />
                            </SelectTrigger>
                          </FormControl>
                          <SelectContent>
                            {scoreOptions.map((v) => (
                              <SelectItem key={v} value={v}>
                                {v}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                        <FormMessage />
                      </FormItem>
                    )}
                  />
                ))}
              </div>
            </div>

            <DialogFooter>
              <DialogClose asChild>
                <Button variant="outline" disabled={mutation.isPending}>
                  Cancel
                </Button>
              </DialogClose>
              <LoadingButton type="submit" loading={mutation.isPending}>
                Save
              </LoadingButton>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  )
}

export default AddUseCase
