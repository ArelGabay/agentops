import { useQuery } from "@tanstack/react-query";

import { getAgentsSummary } from "../services";
import { queryKeys } from "./queryKeys";

// This hook is the React Query wrapper for the Agents summary endpoint.

export function useAgentsSummary() {
  return useQuery({
    queryKey: queryKeys.agentsSummary(),
    queryFn: getAgentsSummary,
  });
}
