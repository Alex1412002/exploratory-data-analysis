"use client";

import { useRouter } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Clock } from "lucide-react";
import { MiningRun } from "@/hooks/use-mining-runs";

const statusColor: Record<string, string> = {
  RUNNING: "bg-blue-500/20 text-blue-200",
  SUCCESS: "bg-emerald-500/20 text-emerald-200",
  FAILED: "bg-rose-500/20 text-rose-200",
};

interface RunsHistoryProps {
  datasetId: string;
  history?: any[];
  isLoading: boolean;
  isError: boolean;
  error: unknown;
  onClickMining: (id: string) => void;
}

const RunsHistory = ({ datasetId, history, isLoading, isError, error, onClickMining }: RunsHistoryProps) => {
  
  const router = useRouter();

  return (
    <Card className="border-slate-100/10 bg-[#303034] text-foreground flex h-full min-h-0 flex-col overflow-hidden p-2 rounded-md">
      <CardContent className="flex flex-1 flex-col gap-3 overflow-hidden min-h-0 p-0">
        <div className="flex gap-4 p-2 items-center ">
          <Clock className="w-6 h-6 text-slate-100/80"/>
          <div>Historique des exécutions</div>
        </div>
        {isLoading && <Skeleton className="h-24 w-full" />}
        {isError && (
          <p className="text-sm text-red-400">
            {(error as Error)?.message ?? "Impossible de charger l'historique."}
          </p>
        )}
        {!isLoading && !isError && (history?.length ?? 0) === 0 && (
          <p className="text-sm text-muted-foreground">
            Aucun run enregistré pour ce dataset.
          </p>
        )}
        {!isLoading && !isError && (history?.length ?? 0) > 0 && (
          <ScrollArea className="flex-1 pr-1 min-h-0">
            <ul className="space-y-3">
              {history?.map((run) => (
                <li
                  key={run.id}
                  className="flex flex-col gap-2 rounded-md border border-slate-100/10 bg-[#1f1f21] p-3 md:flex-row md:items-center md:justify-between cursor-pointer hover:bg-slate-100/10"
                  onClick={() => {if (run.status === "SUCCESS") onClickMining(run.id)}}
                >
                  <div>
                    <div className="flex items-center gap-2 text-sm font-semibold text-white">
                      <span>{run.algorithm ?? "Sampling"}</span>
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
                </li>
              ))}
            </ul>
          </ScrollArea>
        )}
      </CardContent>
    </Card>
  );
};

export default RunsHistory;
