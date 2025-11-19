"use client";

import { useQuery } from "@tanstack/react-query";
import { prettyFetch } from "@/lib/pretty-fetch";

export interface MiningResultPayload {
  dataframe: Array<Record<string, unknown>>;
  columns: string[];
  row_count: number;
  data_type?: string;
  metadata?: Record<string, unknown>;
}

interface UseMiningResultParams {
  datasetId?: string;
  filePath?: string | null;
  runId?: string | null;
}

export function useMiningResult({
  datasetId,
  filePath,
  runId,
}: UseMiningResultParams) {
  const payload = runId ? { runId } : { datasetId, filePath };
  return useQuery<MiningResultPayload>({
    queryKey: ["mining-result", datasetId, filePath, runId],
    queryFn: () =>
      prettyFetch("/api/mining/result", {
        method: "POST",
        body: payload,
      }),
    enabled: Boolean(runId || (datasetId && filePath)),
  });
}
