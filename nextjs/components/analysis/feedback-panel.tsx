"use client";

import { useState, useMemo, useEffect, ReactNode } from "react";
import { useSearchParams } from "next/navigation";
import { useMiningResult } from "@/hooks/use-mining-result";
import { useMiningRun } from "@/hooks/use-mining-run";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Skeleton } from "@/components/ui/skeleton";
import { ThumbsUp, ThumbsDown, RefreshCw, Play } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

interface FeedbackPanelProps {
  header: any;
}

export default function FeedbackPanel({ header }: FeedbackPanelProps) {
  const searchParams = useSearchParams();
  const runId = searchParams.get("run");
  const datasetId = header?.id;

  const { data: runData } = useMiningRun(runId ?? undefined);
  const resolvedFilePath = runData?.minedFilePath;

  // State for feedback
  const [likes, setLikes] = useState<Set<number>>(new Set());
  const [dislikes, setDislikes] = useState<Set<number>>(new Set());
  const [isRefining, setIsRefining] = useState(false);
  const [rows, setRows] = useState<Record<string, unknown>[]>([]);

  // Fetch initial results (full pool)
  const {
    data,
    isLoading: isMiningLoading,
    isError,
    error,
  } = useMiningResult({
    datasetId,
    filePath: resolvedFilePath,
    runId: runId ?? undefined,
  });

  // Reset state when runId changes
  useEffect(() => {
    setRows([]);
    setLikes(new Set());
    setDislikes(new Set());
  }, [runId]);

  // Initialize rows from data
  useEffect(() => {
    if (data?.dataframe && rows.length === 0) {
      const source = (data.dataframe ?? []) as Record<string, unknown>[];
      // Les données viennent du backend, on les utilise telles quelles
      setRows(source);
    }
  }, [data, rows.length]);

  // Colonnes à masquer si toutes les valeurs sont null/undefined
  const OPTIONAL_COLUMNS = ["lift", "confidence", "leverage", "conviction"];

  const columns = useMemo(() => {
    const baseCols = data?.columns ?? [];

    // Filtrer les colonnes optionnelles si toutes leurs valeurs sont null
    const columnsToHide = OPTIONAL_COLUMNS.filter((col) => {
      return rows.every((row) => row[col] === null || row[col] === undefined);
    });

    const filteredCols = baseCols.filter((c) => !columnsToHide.includes(c));

    // Always ensure score is the first column if present
    const hasScore = filteredCols.includes("score");
    const otherCols = filteredCols.filter((c) => c !== "score");
    return hasScore ? ["score", ...otherCols] : otherCols;
  }, [data, rows]);

  const handleLike = (index: number) => {
    const newLikes = new Set(likes);
    const newDislikes = new Set(dislikes);
    if (newLikes.has(index)) {
      newLikes.delete(index);
    } else {
      newLikes.add(index);
      newDislikes.delete(index);
    }
    setLikes(newLikes);
    setDislikes(newDislikes);
  };

  const handleDislike = (index: number) => {
    const newLikes = new Set(likes);
    const newDislikes = new Set(dislikes);
    if (newDislikes.has(index)) {
      newDislikes.delete(index);
    } else {
      newDislikes.add(index);
      newLikes.delete(index);
    }
    setLikes(newLikes);
    setDislikes(newDislikes);
  };

  const handleRefine = async () => {
    if (!runId) return;
    setIsRefining(true);

    try {
      // Construct feedback payload
      // Transform patterns to have "pattern" field that backend expects
      const feedback = [];
      for (const idx of likes) {
        const row = rows[idx];
        feedback.push({
          pattern: {
            ...row,
            pattern: row.items ?? row.pattern ?? [], // Backend expects "pattern" not "items"
          },
          feedback: "like",
        });
      }
      for (const idx of dislikes) {
        const row = rows[idx];
        feedback.push({
          pattern: {
            ...row,
            pattern: row.items ?? row.pattern ?? [], // Backend expects "pattern" not "items"
          },
          feedback: "dislike",
        });
      }

      const response = await fetch("/api/mining/sample", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          runId,
          feedback,
          k: 50,
        }),
      });

      if (!response.ok) {
        throw new Error("Erreur lors du raffinement");
      }

      const result = await response.json();

      if (result.success && Array.isArray(result.patterns)) {
        setRows(result.patterns);
        // Reset feedback as we have a new set of patterns
        setLikes(new Set());
        setDislikes(new Set());
      }
    } catch (err) {
      console.error(err);
      alert("Erreur lors de la communication avec le serveur de sampling.");
    } finally {
      setIsRefining(false);
    }
  };

  if (!runId) {
    return (
      <Card className="border-slate-100/10 bg-[#303034] text-foreground m-4">
        <CardContent className="py-8 text-center">
          <p className="text-muted-foreground mb-4">
            Veuillez d'abord sélectionner une exécution de mining dans l'onglet
            "Pattern Mining".
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="flex h-[calc(100vh-8rem)] flex-col gap-4 p-4">
      <div className="flex flex-none flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-xl font-semibold text-white">
            Exploration Interactive
          </h1>
          <p className="text-xs text-slate-300">
            Donnez votre avis sur les motifs pour affiner les résultats.
          </p>
        </div>
        <div className="flex gap-3 items-center">
          <div className="flex gap-2 text-xs text-muted-foreground mr-4">
            <span className="flex items-center gap-1">
              <ThumbsUp className="w-3 h-3 text-green-500" /> {likes.size} aimés
            </span>
            <span className="flex items-center gap-1">
              <ThumbsDown className="w-3 h-3 text-red-500" /> {dislikes.size}{" "}
              rejetés
            </span>
          </div>
          <Button
            onClick={handleRefine}
            disabled={isRefining || (likes.size === 0 && dislikes.size === 0)}
            variant="secondary"
          >
            {isRefining ? (
              <RefreshCw className="w-4 h-4 mr-2 animate-spin" />
            ) : (
              <Play className="w-4 h-4 mr-2" />
            )}
            Raffiner les résultats
          </Button>
        </div>
      </div>

      <Card className="flex flex-1 flex-col overflow-hidden border-slate-100/10 bg-[#303034] text-foreground">
        <CardHeader className="flex-none pb-2 pt-4">
          <CardTitle className="text-sm flex justify-between items-center">
            <span>Échantillon de motifs ({rows.length})</span>
            <span className="text-xs font-normal text-muted-foreground">
              Sélectionnez les motifs pertinents
            </span>
          </CardTitle>
        </CardHeader>
        <CardContent className="flex-1 overflow-hidden p-0">
          {isMiningLoading && <Skeleton className="h-full w-full" />}
          {isError && (
            <div className="p-4">
              <p className="text-sm text-red-400">
                {(error as Error)?.message ??
                  "Impossible de charger les données."}
              </p>
            </div>
          )}
          {!isMiningLoading && !isError && rows.length > 0 && (
            <ScrollArea className="h-full w-full">
              <div className="p-0">
                <table className="min-w-full text-sm border-collapse">
                  <thead className="bg-slate-100/5 sticky top-0 z-10 backdrop-blur-sm">
                    <tr>
                      <th className="w-24 px-3 py-2 text-left font-semibold border-b border-muted/40 bg-background/60 backdrop-blur-sm whitespace-nowrap text-slate-100">
                        Avis
                      </th>
                      {columns.map((column) => (
                        <th
                          key={column}
                          className="px-3 py-2 text-left font-semibold border-b border-muted/40 bg-background/60 backdrop-blur-sm whitespace-nowrap text-slate-100"
                        >
                          {column}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {rows.map((row, idx) => {
                      const isLiked = likes.has(idx);
                      const isDisliked = dislikes.has(idx);

                      return (
                        <tr
                          key={`row-${idx}`}
                          className={cn(
                            "border-b border-slate-100/10 transition-colors",
                            isLiked
                              ? "bg-green-900/20 hover:bg-green-900/30"
                              : isDisliked
                              ? "bg-red-900/10 hover:bg-red-900/20 opacity-60"
                              : idx % 2 === 0
                              ? "bg-slate-100/10"
                              : "bg-slate-100/5"
                          )}
                        >
                          <td className="px-3 py-2">
                            <div className="flex gap-1">
                              <Button
                                variant="ghost"
                                size="icon"
                                className={cn(
                                  "h-6 w-6 rounded-full",
                                  isLiked
                                    ? "text-green-500 bg-green-500/10"
                                    : "text-slate-400 hover:text-green-500"
                                )}
                                onClick={() => handleLike(idx)}
                              >
                                <ThumbsUp className="h-3 w-3" />
                              </Button>
                              <Button
                                variant="ghost"
                                size="icon"
                                className={cn(
                                  "h-6 w-6 rounded-full",
                                  isDisliked
                                    ? "text-red-500 bg-red-500/10"
                                    : "text-slate-400 hover:text-red-500"
                                )}
                                onClick={() => handleDislike(idx)}
                              >
                                <ThumbsDown className="h-3 w-3" />
                              </Button>
                            </div>
                          </td>
                          {columns.map((column) => (
                            <td
                              key={column}
                              className="px-3 py-2 text-foreground/90"
                            >
                              {renderCellValue(row[column])}
                            </td>
                          ))}
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </ScrollArea>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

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
  if (value === null || value === undefined) {
    return "";
  }
  if (typeof value === "number" && !Number.isInteger(value)) {
    return value.toFixed(4);
  }
  return String(value);
};
