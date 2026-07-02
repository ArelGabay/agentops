import { useQuery } from "@tanstack/react-query";

import { getAgentsSummary } from "../services";
import { queryKeys } from "./queryKeys";

export function useAgentsSummary() {
  return useQuery({
    queryKey: queryKeys.agentsSummary(),
    queryFn: getAgentsSummary,
  });
}
