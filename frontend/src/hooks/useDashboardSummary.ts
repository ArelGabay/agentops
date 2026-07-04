import { useQuery } from "@tanstack/react-query";

import { getDashboardSummary } from "../services";
import { queryKeys } from "./queryKeys";

export function useDashboardSummary(range: "7d" | "30d" | "90d" = "7d") {
  return useQuery({
    queryKey: queryKeys.dashboardSummary(range),
    queryFn: () => getDashboardSummary(range),
  });
}
