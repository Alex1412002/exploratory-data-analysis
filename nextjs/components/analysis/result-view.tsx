"use client";

import Link from "next/link";
import { useMemo, type ReactNode } from "react";
import { useParams, useSearchParams } from "next/navigation";
import { useGetDatasetHeader } from "@/hooks/use-get-dataset-header";
import { useMiningResult } from "@/hooks/use-mining-result";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Skeleton } from "@/components/ui/skeleton";
import { useMiningRun } from "@/hooks/use-mining-run";
import { MessageSquare } from "lucide-react";
import { DatasetHeader } from "@/app/types/dataset";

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
  algorithm: string;
  datasetId: string;
  filePath: string;
  runId?: string;
}

const MiningResultView = ({ header, algorithm, datasetId, filePath, runId }: MiningResultViewProps) => {


  const { data, isLoading, isError, error } = useMiningResult({
    datasetId,
    filePath,
    runId,
  });

  const rows = useMemo<Record<string, unknown>[]>(() => {
    const source = (data?.dataframe ?? []) as Record<string, unknown>[];
    return source.slice(0, 100);
  }, [data]);

  const ignoreColumns = ["pattern_str", "pattern_id", "lift", "confidence", "leverage", "conviction"];
  const columns = (data?.columns ?? []).filter((column) => !ignoreColumns.includes(column));
  const statistics =
    (data?.metadata?.statistics as Record<string, unknown> | undefined) ?? {};

  const priorityStats = [
    "n_transactions",
    "total_sequences",
    "min_support_count",
    "max_pattern_length",
    "avg_pattern_length",
  ];

  const displayedStats = Object.entries(statistics)
    .filter(([key]) => priorityStats.includes(key))
    .slice(0, 4);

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
  if (value === null || value === undefined) {
    return "";
  }
  return String(value);
};

export default MiningResultView;
