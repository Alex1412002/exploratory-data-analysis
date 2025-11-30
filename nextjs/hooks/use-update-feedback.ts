// hooks/use-run-mining.ts
"use client";
import { useMutation } from "@tanstack/react-query";
import { prettyFetch } from "@/lib/pretty-fetch";

export type FeedbackItem = {
  pattern: Record<string, unknown>;
  feedback: "like" | "dislike";
};

export interface UpdateFeedbackInput {
  datasetId: string;
  feedback: FeedbackItem[];
}

export interface UpdateFeedbackResponse {
  success: boolean;
  message: string;
}

export function useUpdateFeedback() {
  return useMutation<UpdateFeedbackResponse, Error, UpdateFeedbackInput>({
    mutationFn: ({ datasetId, feedback }: UpdateFeedbackInput) =>
      prettyFetch(`/api/mining/feedback`, {
        method: "POST",
        body: { datasetId, feedback },
      }),
  });
}
