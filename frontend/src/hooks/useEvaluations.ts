import { useQuery } from "@tanstack/react-query";

import { getEvaluations } from "../services";
import { queryKeys } from "./queryKeys";

// This hook loads the evaluations table data with a page-level row limit.

export function useEvaluations(limit = 25) {
  return useQuery({
    queryKey: queryKeys.evaluations(limit),
    queryFn: () => getEvaluations(limit),
  });
}
