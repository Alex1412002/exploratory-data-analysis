"use client";

import { useEffect, useMemo, useState } from "react";

import { DatasetData, DatasetHeader } from "@/app/types/dataset";

import { useRouter } from "next/navigation";
import RunsHistory from "./runs-history";
import { Clock, Download } from "lucide-react";
import { MiningRun, useMiningRuns } from "@/hooks/use-mining-runs";
import StatusBadge from "./status-badge";
import { Badge } from "../ui/badge";
import { Tooltip, TooltipContent, TooltipTrigger } from "../ui/tooltip";
import RunAlgorithmButton from "./run-mining-button";
import { Button } from "../ui/button";
import { useMiningResult } from "@/hooks/use-mining-result";
import RunSamplingButton from "./run-sampling-button";
import MiningResultView from "./mining-result-view";
import { useRunSampling } from "@/hooks/use-run-sampling";
import { useSamplingRuns } from "@/hooks/use-sampling-runs";
import SamplingResultView from "./sampling-result-view";
import { useFeedback } from "@/hooks/use-feedback";


interface MiningPanelProps {
  header: DatasetHeader | null;
  dataset: DatasetData | null;
}

function formatBytes(bytes: number) {
	if (bytes === 0) return "0 B";
	const k = 1024;
	const sizes = ["B", "KB", "MB", "GB"];
	const i = Math.floor(Math.log(bytes) / Math.log(k));
	return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
}



const MiningPanel = ({ header, dataset }: MiningPanelProps) => {
  const router = useRouter();
  const { data, isLoading, isError, error } = useMiningRuns(header?.id ?? "");
  const { data: samplingData, isLoading: samplingLoading, isError: samplingError } = useSamplingRuns(header?.id ?? "");
  const { data: feedbackData, isLoading: feedbackLoading, isError: feedbackError } = useFeedback(header?.id ?? "");
  const [isMining, setIsMining] = useState(false);
  const [currentRun, setCurrentRun] = useState<MiningRun | null>(null);
  const [currentRunId, setCurrentRunId] = useState<string | null>(null);
  const [samplingView, setSamplingView] = useState(false);
  const [samplingRun, setSamplingRun] = useState<any>(null);

  useEffect(() => {
    if (data && data.length > 0) {
      console.log(data[0]);
      setCurrentRun(data[0]);
      setCurrentRunId(data[0].id)
      console.log(data)
    }
  }, [data, samplingData]);

  const runs = useMemo(() => {
    if (!data && !samplingData) return [];
    const combinedRuns = [...(data || []), ...(samplingData || [])];
    return combinedRuns.sort((a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime());
  }, [data, samplingData]);
    

  const onClickMining = (id: string) => {
    const run = runs?.find((run) => run.id === id);
    console.log(run);
    if (run) {
      if (run.algorithm) {
        setCurrentRun(run);
        setCurrentRunId(run.id);
        setSamplingView(false);
      } else {  
        setSamplingRun(run);
        setSamplingView(true);
      }
    }
  }

  const downloadDataset = () => {
		if (!dataset) return;
		const blob = new Blob([dataset.content], { type: "text/plain" });
		const url = window.URL.createObjectURL(blob);
		const a = document.createElement("a");
		a.href = url;
		a.download =
			dataset.name + (dataset.extension ? `.${dataset.extension}` : "");
		a.click();
		window.URL.revokeObjectURL(url);
	};

  if (!header || isLoading || data === undefined) {
    return (
      // faire un skeleton ici plus tard
      <div className="text-sm text-red-300">
        Impossible de charger les informations du dataset.
      </div>
    );
  }

  if (header.preprocessing === "NONE") {
    return (
      <div className="flex items-center justify-center h-full w-full">
        <div className="bg-slate-100/10 border border-slate-100/20 rounded-lg p-8 max-w-md text-center space-y-6">
          <div className="space-y-2">
            <svg
              className="w-12 h-12 mx-auto text-red-400"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
              />
            </svg>
            <h3 className="text-lg font-semibold text-slate-100">
              Preprocessing requis
            </h3>
            <p className="text-sm text-slate-300">
              Il est impossible de miner ce dataset car aucun preprocessing n&apos;a été effectué.
            </p>
          </div>
          <button
            onClick={() => router.push(`/analysis/${header.id}`)}
            className="bg-slate-100 text-black px-6 py-2.5 rounded-md font-medium hover:bg-slate-100/70 transition-colors w-full"
          >
            Effectuer le preprocessing
          </button>
        </div>
      </div>
    );
  }
  const isSequential = header.data_type === "sequentiel";
  return (
    <div className="h-full flex gap-6 min-h-0">
      <div className="flex-1 max-w-[75%]  min-h-0">
        <div className="flex items-center justify-between mb-4">
          <div className="flex gap-4 items-center">
            <div className="text-2xl font-bold">
              {header.name}.
              {header.extension ?? ""}
            </div>
            <div className="text-slate-100/60 pt-1">{formatBytes(header.size)}</div>
            <div className="flex gap-x-2">
              <Badge>{header.data_type}</Badge>
              <Badge>{header.file_type}</Badge>
            </div>
            <Tooltip>
              <TooltipTrigger asChild>
                <Button
                  className="bg-slate-100/5 hover:bg-slate-100/10"
                  onClick={downloadDataset}
                >
                  <Download />
                </Button>
              </TooltipTrigger>
              <TooltipContent>Télécharger le dataset</TooltipContent>
            </Tooltip>
          </div>
          {header.hasMiningRun ? (
            <RunSamplingButton header={header} miningRunId={currentRunId!}/>
          ) : (
            <RunAlgorithmButton header={header} setIsMining={setIsMining}/>
          )}
        </div>
        <div className="flex flex-col h-[90%]">
        {(currentRun || samplingRun) && (
          <>
            <div className="flex items-center w-full">
              <div className="bg-slate-100/10 flex gap-x-4 p-2 rounded-t-md items-center w-full ">
                <div className="font-semibold text-lg">{!samplingView ? currentRun!.algorithm : "Sampling"}</div>
                <div className="text-xs text-slate-100/60">{"min_support"}: {samplingView ? "" : currentRun?.params?.min_support as string}</div>
                <div className="text-xs text-slate-100/60">{"min_confidence"}: {samplingView ? "" : currentRun?.params?.min_confidence as string}</div>
                <div className="text-xs text-slate-100/60">{"max_patterns"}: {samplingView ? "" : currentRun?.params?.max_patterns as string}</div>
                <StatusBadge status={samplingView ? samplingRun!.status : currentRun!.status}/>
              </div>
              
              
            </div>
            <div className="bg-slate-100/5 flex gap-x-4 rounded-b-md h-full ">
              {isMining && <>
                <div className="h-full flex flex-col w-full items-center justify-center">
                  <div className="flex items-center gap-x-2">
                    <Clock/>
                    <div>En cours</div>
                  </div>
                </div>
              </>}
              {!isMining && currentRun && currentRunId && !samplingView && <MiningResultView header={header} algorithm={currentRun.algorithm} datasetId={header.id} filePath={currentRun.minedFilePath!} runId={currentRunId}/>
              }
              {!isMining && samplingRun && samplingView && <SamplingResultView header={header} datasetId={header.id} filePath={samplingRun.minedFilePath!} runId={samplingRun.id} feedback={feedbackData ?? []}/>
              }
            </div>
          </>
        )}
        </div>
        
      </div>
      <div className="min-w-[25%]">
        <RunsHistory datasetId={header.id} history={runs} isLoading={isLoading} isError={isError} error={error} onClickMining={onClickMining}/>
      </div>
    </div>
  );
};

export default MiningPanel;


