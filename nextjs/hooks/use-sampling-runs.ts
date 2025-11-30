"use client";

import { useQuery } from "@tanstack/react-query";
import { prettyFetch } from "@/lib/pretty-fetch";

export interface RunSampling {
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

export function useSamplingRuns(datasetId?: string) {
  return useQuery<RunSampling[]>({
    queryKey: ["run-samplings", datasetId],
    queryFn: () =>
      prettyFetch(
        `/api/mining/samples?datasetId=${encodeURIComponent(datasetId!)}`
      ),
    enabled: Boolean(datasetId),
  });
}
