"use client";

import { useQuery } from "@tanstack/react-query";
import { prettyFetch } from "@/lib/pretty-fetch";
import type { MiningRun } from "./use-mining-runs";

export function useMiningRun(runId?: string) {
  return useQuery<MiningRun>({
    queryKey: ["mining-run", runId],
    queryFn: () => prettyFetch(`/api/mining/runs/${runId}`),
    enabled: Boolean(runId),
  });
}
