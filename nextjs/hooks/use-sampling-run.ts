"use client";

import { useQuery } from "@tanstack/react-query";
import { prettyFetch } from "@/lib/pretty-fetch";

export function useSamplingRun(runId?: string) {
  return useQuery<any>({
    queryKey: ["mining-run", runId],
    queryFn: () => prettyFetch(`/api/mining/samples/${runId}`),
    enabled: Boolean(runId),
  });
}
