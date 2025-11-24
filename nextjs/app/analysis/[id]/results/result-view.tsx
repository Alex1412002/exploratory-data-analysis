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

const MiningResultView = () => {
  const params = useParams() as { id: string };
  const searchParams = useSearchParams();
  const datasetId = params.id;
  const filePathFromQuery = searchParams.get("file");
  const runId = searchParams.get("run");
  const algorithmFromQuery = searchParams.get("algo");

  const { data: header } = useGetDatasetHeader(datasetId);
  const { data: runData } = useMiningRun(runId ?? undefined);

  const resolvedFilePath = runData?.minedFilePath ?? filePathFromQuery;
  const resolvedAlgorithm = runData?.algorithm ?? algorithmFromQuery;

  const { data, isLoading, isError, error } = useMiningResult({
    datasetId,
    filePath: resolvedFilePath,
    runId: runId ?? undefined,
  });

  const rows = useMemo<Record<string, unknown>[]>(() => {
    const source = (data?.dataframe ?? []) as Record<string, unknown>[];
    return source.slice(0, 100);
  }, [data]);

  const columns = data?.columns ?? [];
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
    <div className="flex h-[calc(100vh-8rem)] flex-col gap-2">
      <div className="flex flex-none flex-col gap-2 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-xs text-muted-foreground">Dataset sélectionné</p>
          <h1 className="text-xl font-semibold text-white">
            {header?.name ?? "Dataset"}
          </h1>
          <p className="text-xs text-slate-300">
            {resolvedAlgorithm
              ? `Résultats de ${resolvedAlgorithm}`
              : "Résultats minés"}
          </p>
        </div>
        <div className="flex gap-2">
          <Button asChild variant="outline" size="sm">
            <Link href={`/analysis/${datasetId}?panel=mining`}>
              Retour au mining panel
            </Link>
          </Button>
          <Button asChild variant="secondary" size="sm">
            <Link
              href={`/analysis/${datasetId}?panel=feedback&run=${runId ?? ""}`}
            >
              <MessageSquare className="mr-2 h-4 w-4" />
              Donner du feedback
            </Link>
          </Button>
        </div>
      </div>

      {!resolvedFilePath && (
        <Card className="border-slate-100/10 bg-[#303034] text-foreground">
          <CardContent className="py-4 text-sm">
            Aucun fichier de résultat spécifié. Relancez un algorithme depuis le
            panneau Mining pour générer des résultats.
          </CardContent>
        </Card>
      )}

      {resolvedFilePath && (
        <>
          <div className="grid flex-none grid-cols-1 gap-2 md:grid-cols-2">
            <Card className="border-slate-100/10 bg-[#303034] text-foreground">
              <CardHeader className="pb-1 pt-2">
                <CardTitle className="text-sm">Vue d'ensemble</CardTitle>
              </CardHeader>
              <CardContent className="grid grid-cols-2 gap-2 pb-2 md:grid-cols-4">
                <OverviewTile
                  label="Motifs"
                  value={formatDisplayValue(data?.row_count)}
                />
                <OverviewTile
                  label="Colonnes"
                  value={formatDisplayValue(columns.length)}
                />
                <OverviewTile
                  label="Type"
                  value={formatDisplayValue(
                    data?.data_type ?? header?.data_type
                  )}
                />
                <OverviewTile
                  label={
                    "min_support_ratio" in statistics ? "Support" : "Algorithme"
                  }
                  value={
                    "min_support_ratio" in statistics
                      ? formatNumber(statistics.min_support_ratio)
                      : formatDisplayValue(
                          resolvedAlgorithm ?? data?.metadata?.algorithm ?? "-"
                        )
                  }
                />
              </CardContent>
            </Card>

            {displayedStats.length > 0 && (
              <Card className="border-slate-100/10 bg-[#303034] text-foreground">
                <CardHeader className="pb-1 pt-2">
                  <CardTitle className="text-sm">
                    Statistiques d'exécution
                  </CardTitle>
                </CardHeader>
                <CardContent className="grid grid-cols-2 gap-2 pb-2 sm:grid-cols-2 lg:grid-cols-4">
                  {displayedStats.map(([key, value]) => (
                    <OverviewTile
                      key={key}
                      label={key}
                      value={formatNumber(value)}
                    />
                  ))}
                </CardContent>
              </Card>
            )}
          </div>

          <Card className="flex flex-1 flex-col overflow-hidden border-slate-100/10 bg-[#303034] text-foreground">
            <CardHeader className="flex-none pb-1 pt-2">
              <CardTitle className="text-sm">
                Motifs (max 100 premières lignes)
              </CardTitle>
            </CardHeader>
            <CardContent className="flex-1 overflow-hidden p-0">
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
                <ScrollArea className="h-full w-full">
                  <div className="p-0">
                    <table className="min-w-full text-sm border-collapse">
                      <thead className="bg-slate-100/5 sticky top-0 z-10 backdrop-blur-sm">
                        <tr>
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
                  </div>
                </ScrollArea>
              )}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
};

const OverviewTile = ({ label, value }: { label: string; value: string }) => (
  <div className="rounded-md border border-slate-100/10 bg-[#1f1f21] px-2 py-1">
    <p className="text-[10px] uppercase tracking-wide text-slate-200">
      {label}
    </p>
    <p className="text-sm font-semibold text-white">{String(value ?? "-")}</p>
  </div>
);

const formatDisplayValue = (value: unknown): string => {
  if (typeof value === "number") {
    return formatNumber(value);
  }
  if (typeof value === "string") {
    return value;
  }
  if (value === null || value === undefined) {
    return "-";
  }
  return JSON.stringify(value);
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
