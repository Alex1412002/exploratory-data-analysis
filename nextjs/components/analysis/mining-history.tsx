"use client";

import { useRouter } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { useMiningRuns } from "@/hooks/use-mining-runs";
import { ScrollArea } from "@/components/ui/scroll-area";

const statusColor: Record<string, string> = {
  RUNNING: "bg-blue-500/20 text-blue-200",
  SUCCESS: "bg-emerald-500/20 text-emerald-200",
  FAILED: "bg-rose-500/20 text-rose-200",
};

const MiningHistory = ({ datasetId }: { datasetId: string }) => {
  const { data, isLoading, isError, error } = useMiningRuns(datasetId);
  const router = useRouter();

  return (
    <Card className="border-slate-100/10 bg-[#303034] text-foreground flex h-full min-h-0 flex-col overflow-hidden">
      <CardHeader>
        <CardTitle>Historique des exécutions</CardTitle>
      </CardHeader>
      <CardContent className="flex flex-1 flex-col gap-3 overflow-hidden min-h-0">
        {isLoading && <Skeleton className="h-24 w-full" />}
        {isError && (
          <p className="text-sm text-red-400">
            {(error as Error)?.message ?? "Impossible de charger l'historique."}
          </p>
        )}
        {!isLoading && !isError && (data?.length ?? 0) === 0 && (
          <p className="text-sm text-muted-foreground">
            Aucun run enregistré pour ce dataset.
          </p>
        )}
        {!isLoading && !isError && (data?.length ?? 0) > 0 && (
          <ScrollArea className="flex-1 pr-3 min-h-0">
            <ul className="space-y-3">
              {data?.map((run) => (
                <li
                  key={run.id}
                  className="flex flex-col gap-2 rounded-md border border-slate-100/10 bg-[#1f1f21] p-3 md:flex-row md:items-center md:justify-between"
                >
                  <div>
                    <div className="flex items-center gap-2 text-sm font-semibold text-white">
                      <span>{run.algorithm}</span>
                      <Badge className={statusColor[run.status] ?? ""}>
                        {run.status}
                      </Badge>
                    </div>
                    <p className="text-xs text-slate-400">
                      Lancé le {new Date(run.createdAt).toLocaleString("fr-FR")}
                    </p>
                    {run.errorMessage && (
                      <p className="text-xs text-rose-400">
                        {run.errorMessage}
                      </p>
                    )}
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      disabled={run.status !== "SUCCESS" || !run.minedFilePath}
                      onClick={() =>
                        router.push(
                          `/analysis/${datasetId}/results?run=${run.id}`
                        )
                      }
                    >
                      Voir les résultats
                    </Button>
                  </div>
                </li>
              ))}
            </ul>
          </ScrollArea>
        )}
      </CardContent>
    </Card>
  );
};

export default MiningHistory;
