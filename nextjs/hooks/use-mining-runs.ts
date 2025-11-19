"use client";

import { useQuery } from "@tanstack/react-query";
import { prettyFetch } from "@/lib/pretty-fetch";

export interface MiningRun {
  id: string;
  datasetId: string;
  algorithm: string;
  minedFilePath?: string | null;
  status: "RUNNING" | "SUCCESS" | "FAILED";
  errorMessage?: string | null;
  params?: Record<string, unknown> | null;
  createdAt: string;
  updatedAt: string;
}

export function useMiningRuns(datasetId?: string) {
  return useQuery<MiningRun[]>({
    queryKey: ["mining-runs", datasetId],
    queryFn: () =>
      prettyFetch(
        `/api/mining/runs?datasetId=${encodeURIComponent(datasetId!)}`
      ),
    enabled: Boolean(datasetId),
  });
}
