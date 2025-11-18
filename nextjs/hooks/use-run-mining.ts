// hooks/use-run-mining.ts
"use client";
import { useMutation } from "@tanstack/react-query";
import { prettyFetch } from "@/lib/pretty-fetch";

export type MiningAlgorithm =
  | "apriori"
  | "eclat"
  | "fpgrowth"
  | "prefixspan"
  | "spade"
  | "spam";

export interface RunMiningInput {
  datasetId: string;
  algo: MiningAlgorithm;
  params?: Record<string, unknown>;
}

export function useRunMining() {
  return useMutation({
    mutationFn: ({ datasetId, algo, params }: RunMiningInput) =>
      prettyFetch(`/api/mining/run`, {
        method: "POST",
        body: { datasetId, algo, params },
      }),
  });
}
