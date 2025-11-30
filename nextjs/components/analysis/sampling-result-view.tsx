"use client";

import Link from "next/link";
import { useEffect, useMemo, type ReactNode } from "react";
import { useParams, useSearchParams } from "next/navigation";
import { useGetDatasetHeader } from "@/hooks/use-get-dataset-header";
import { useMiningResult } from "@/hooks/use-mining-result";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Skeleton } from "@/components/ui/skeleton";
import { useMiningRun } from "@/hooks/use-mining-run";
import { MessageSquare, ThumbsDown, ThumbsUp } from "lucide-react";
import { DatasetHeader } from "@/app/types/dataset";
import { useSamplingRun } from "@/hooks/use-sampling-run";
import { FeedbackItem, useUpdateFeedback } from "@/hooks/use-update-feedback";
import { cn } from "@/lib/utils";
import { useQueryClient } from "@tanstack/react-query";

const formatNumber = (value: unknown): string => {
  if (typeof value === "number") {
    return new Intl.NumberFormat("fr-FR", { maximumFractionDigits: 4 }).format(
      value
    );
  }
  if (typeof value === "string") {
    return value;
  }
  if (value === null || value === undefined) {
    return "-";
  }
  return JSON.stringify(value);
};

interface MiningResultViewProps {
  header: DatasetHeader;
  datasetId: string;
  filePath: string;
  runId?: string;
  feedback: FeedbackItem[];
}

const isPatternLiked = (pattern: string[], feedback: FeedbackItem[]) => {
  const key = JSON.stringify(pattern);
  const existing = feedback.find(item => JSON.stringify((item.pattern as any).pattern) === key);
  return existing?.feedback === "like";
}

const isPatternDisliked = (pattern: string[], feedback: FeedbackItem[]) => {
  const key = JSON.stringify(pattern);
  const existing = feedback.find(item => JSON.stringify((item.pattern as any).pattern) === key);
  return existing?.feedback === "dislike";
}

const SamplingResultView = ({ header, datasetId, filePath, runId, feedback }: MiningResultViewProps) => {


  const { data, isLoading, isError, error } = useSamplingRun(runId);
  const updateFeedback = useUpdateFeedback();
  const queryClient = useQueryClient();

  const samePattern = (a: string[], b: string[]) =>
    a.length === b.length && a.every((v, i) => v === b[i]);

  function setFeedback(row: Record<string, unknown>, type: "like" | "dislike") {
    const patternArray = (row.pattern as string[]) || [];
    // feedback = liste actuelle (venant de ton useQuery par ex.)
    const existing = feedback.find(item => samePattern((item.pattern as any).pattern, patternArray));

    let nextFeedback: FeedbackItem[];

    if (existing && existing.feedback === type) {
      // Même statut → toggle OFF → on supprime l'entrée
      nextFeedback = feedback.filter(item => !samePattern((item.pattern as any).pattern, patternArray));
    } else {
      // Nouveau statut → on enlève l'éventuelle entrée existante, puis on ajoute
      nextFeedback = [
        ...feedback.filter(item => !samePattern((item.pattern as any).pattern, patternArray)),
        { pattern: row, feedback: type },
      ];
    }

    updateFeedback.mutate(
      { datasetId, feedback: nextFeedback },
      {
        onSuccess: () => {
          queryClient.invalidateQueries({
            queryKey: ["feedback", datasetId],
          });
        },
      }
    );
  }

  function like(row: Record<string, unknown>) {
    setFeedback(row, "like");
  }

  function dislike(row: Record<string, unknown>) {
    setFeedback(row, "dislike");
  }


  const rows = useMemo<Record<string, unknown>[]>(() => {
    const source = (data?.result ?? []) as Record<string, unknown>[];
    return source.slice(0, 100);
  }, [data]);

  const ignoreColumns = ["pattern_str", "pattern_id", "lift", "confidence", "leverage", "conviction"];

  const columns = ["pattern", "length", "support_absolute", "support_relative", "expected_support", "lift", "leverage", "cosine", "jaccard", "all_confidence"];

//   const displayedStats = Object.entries(statistics)
//     .filter(([key]) => priorityStats.includes(key))
//     .slice(0, 4);

  return (
    <div className="flex flex-col gap-2 w-full overflow-x-auto">
              {isLoading && <Skeleton className="h-full w-full" />}
              {isError && (
                <div className="p-2">
                  <p className="text-sm text-red-400">
                    {(error as Error)?.message ??
                      "Impossible de charger les données."}
                  </p>
                </div>
              )}
              {!isLoading && !isError && rows.length === 0 && (
                <div className="p-2">
                  <p className="text-sm text-muted-foreground">
                    Aucun motif n'a été enregistré pour ce fichier.
                  </p>
                </div>
              )}
              {!isLoading && !isError && rows.length > 0 && (
                <ScrollArea className="h-full w-full p-0">
                    <table className="min-w-full text-sm">
                      <thead className="bg-slate-100/10 sticky top-0 z-10 backdrop-blur-sm">
                        <tr>
                          <th className="w-8"></th>
                          <th className="w-8"></th>
                          {columns.map((column) => (
                            <th
                              key={column}
                              className="px-3 py-2 text-left font-semibold bg-background/60 backdrop-blur-sm whitespace-nowrap text-slate-100"
                            >
                              {column}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {rows.map((row, idx) => (
                          <tr
                            key={`row-${idx}`}
                            className={
                              idx % 2 === 0 ? "bg-slate-100/10" : "bg-slate-100/5"
                            }
                          > 
                            <td>
                                <ThumbsUp className={cn(isPatternLiked(row.pattern as string[], feedback) && "text-green-500 hover:text-green-500", !isPatternLiked(row.pattern as string[], feedback) && "text-slate-100/60 hover:text-slate-100/80" )} onClick={() => like(row)}/>
                            </td>
                            <td className="px-3">
                                <ThumbsDown className={cn(isPatternDisliked(row.pattern as string[], feedback) && "text-red-500 hover:text-red-500", !isPatternDisliked(row.pattern as string[], feedback) && "text-slate-100/60 hover:text-slate-100/80" )} onClick={() => dislike(row)}/>
                            </td>
                            {columns.map((column) => (
                              <td
                                key={column}
                                className="px-3 py-1 text-foreground/90"
                              >
                                {renderCellValue(row[column])}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                </ScrollArea>
              )}
    </div>
  );
};

const renderCellValue = (value: unknown): ReactNode => {
  if (Array.isArray(value)) {
    return value.join(", ");
  }
  if (typeof value === "object" && value !== null) {
    return JSON.stringify(value);
  }
  if (typeof value === "boolean") {
    return value ? "true" : "false";
  }
  if (typeof value === "number") {
    return new Intl.NumberFormat("en-US", { maximumFractionDigits: 3 }).format(value);
  }
  if (value === null || value === undefined) {
    return "";
  }
  return String(value);
};

export default SamplingResultView;
