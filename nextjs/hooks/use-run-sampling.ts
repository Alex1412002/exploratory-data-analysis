// hooks/use-run-mining.ts
"use client";
import { useMutation } from "@tanstack/react-query";
import { prettyFetch } from "@/lib/pretty-fetch";


export interface RunSamplingInput {
  runId: string;
  feedback?: Record<string, unknown>[];
  k: number;
  strategy: string;
}

export interface RunSamplingResponse {
  success: boolean;
  message: string;
  mined_file_path: string;
  runId: string;
}

export function useRunSampling() {
  return useMutation<RunSamplingResponse, Error, RunSamplingInput>({
    mutationFn: ({ runId, feedback, k, strategy }: RunSamplingInput) =>
      prettyFetch(`/api/mining/sample`, {
        method: "POST",
        body: { runId, feedback, k, strategy },
      }),
  });
}
