// Query keys live in one place so React Query caching stays consistent
// across pages, refetches, and invalidations.

export const queryKeys = {
  dashboardSummary: (range: "7d" | "30d" | "90d") =>
    ["dashboard-summary", { range }] as const,
  agentsSummary: () => ["agents-summary"] as const,
  settingsSummary: () => ["settings-summary"] as const,
  traces: (limit: number) => ["traces", { limit }] as const,
  traceDetail: (traceId: string) => ["trace-detail", traceId] as const,
  evaluations: (limit: number) => ["evaluations", { limit }] as const,
};
