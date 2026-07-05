import { useQuery } from "@tanstack/react-query";

import { getTraceDetail } from "../services";
import { queryKeys } from "./queryKeys";

// Trace detail stays disabled until a real trace id exists, and 404s should
// surface directly instead of retrying forever.

export function useTraceDetail(traceId: string) {
  return useQuery({
    queryKey: queryKeys.traceDetail(traceId),
    queryFn: () => getTraceDetail(traceId),
    enabled: traceId.length > 0,
    retry: false,
  });
}
