"use client";

import { useQuery } from "@tanstack/react-query";
import { prettyFetch } from "@/lib/pretty-fetch";
import { FeedbackItem } from "./use-update-feedback";

export function useFeedback(datasetId?: string) {
  return useQuery<FeedbackItem[]>({
    queryKey: ["feedback", datasetId],
    queryFn: () => prettyFetch(`/api/mining/feedback/${datasetId}`),
    enabled: Boolean(datasetId),
  });
}
