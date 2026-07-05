import { useQuery } from "@tanstack/react-query";

import { getDashboardSummary } from "../services";
import { queryKeys } from "./queryKeys";

// The selected dashboard range is part of the cache key so 7D, 30D, and 90D
// can each keep their own API result.

export function useDashboardSummary(range: "7d" | "30d" | "90d" = "7d") {
  return useQuery({
    queryKey: queryKeys.dashboardSummary(range),
    queryFn: () => getDashboardSummary(range),
  });
}
