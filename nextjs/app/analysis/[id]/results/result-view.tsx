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

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
        <div>
          <p className="text-sm text-muted-foreground">Dataset sélectionné</p>
          <h1 className="text-2xl font-semibold text-white">
            {header?.name ?? "Dataset"}
          </h1>
          <p className="text-sm text-slate-300">
            {resolvedAlgorithm
              ? `Résultats de ${resolvedAlgorithm}`
              : "Résultats minés"}
          </p>
        </div>
        <div className="flex gap-3">
          <Button asChild variant="outline">
            <Link href={`/analysis/${datasetId}?panel=mining`}>
              Retour au mining panel
            </Link>
          </Button>
        </div>
      </div>

      {!resolvedFilePath && (
        <Card className="border-slate-100/10 bg-[#303034] text-foreground">
          <CardContent className="py-6 text-sm">
            Aucun fichier de résultat spécifié. Relancez un algorithme depuis le
            panneau Mining pour générer des résultats.
          </CardContent>
        </Card>
      )}

      {resolvedFilePath && (
        <>
          <Card className="border-slate-100/10 bg-[#303034] text-foreground">
            <CardHeader>
              <CardTitle>Vue d'ensemble</CardTitle>
            </CardHeader>
            <CardContent className="grid gap-4 md:grid-cols-4">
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
                value={formatDisplayValue(data?.data_type ?? header?.data_type)}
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

          {statistics && Object.keys(statistics).length > 0 && (
            <Card className="border-slate-100/10 bg-[#303034] text-foreground">
              <CardHeader>
                <CardTitle>Statistiques d'exécution</CardTitle>
              </CardHeader>
              <CardContent className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {Object.entries(statistics).map(([key, value]) => (
                  <OverviewTile
                    key={key}
                    label={key}
                    value={formatNumber(value)}
                  />
                ))}
              </CardContent>
            </Card>
          )}

          <Card className="border-slate-100/10 bg-[#303034] text-foreground">
            <CardHeader>
              <CardTitle>Motifs (max 100 premières lignes)</CardTitle>
            </CardHeader>
            <CardContent>
              {isLoading && <Skeleton className="h-48 w-full" />}
              {isError && (
                <p className="text-sm text-red-400">
                  {(error as Error)?.message ??
                    "Impossible de charger les données."}
                </p>
              )}
              {!isLoading && !isError && rows.length === 0 && (
                <p className="text-sm text-muted-foreground">
                  Aucun motif n'a été enregistré pour ce fichier.
                </p>
              )}
              {!isLoading && !isError && rows.length > 0 && (
                <ScrollArea className="h-[500px] rounded-lg border border-slate-100/10 bg-[#1f1f21]/80">
                  <table className="w-full text-sm">
                    <thead className="bg-[#303034]">
                      <tr className="border-b border-slate-100/15">
                        {columns.map((column) => (
                          <th
                            key={column}
                            className="py-2 px-3 text-left font-semibold text-slate-100"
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
                          className="border-b border-slate-100/10 odd:bg-[#262629] even:bg-[#2f2f33]"
                        >
                          {columns.map((column) => (
                            <td
                              key={column}
                              className="py-2 px-3 text-foreground/90"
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
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
};

const OverviewTile = ({ label, value }: { label: string; value: string }) => (
  <div className="rounded-md border border-slate-100/10 bg-[#1f1f21] p-4">
    <p className="text-xs uppercase tracking-wide text-slate-200">{label}</p>
    <p className="text-lg font-semibold text-white">{String(value ?? "-")}</p>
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
