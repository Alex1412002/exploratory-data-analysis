"use client";

import { useEffect, useState } from "react";
import { useGetDataset } from "@/hooks/use-get-dataset";
import { useGetDatasetHeader } from "@/hooks/use-get-dataset-header";
import { useParams } from "next/navigation";
import { ContentPanel } from "@/components/analysis/content-panel";
import PatternSetupPanel from "@/components/analysis/mining-panel";
import FeedbackPanel from "@/components/analysis/feedback-panel";
import ContentPanelSkeleton from "@/components/analysis/content-panel-skeleton";

interface AnalysisProps {
  panel: "content" | "mining" | "feedback";
  setPanel: (panel: "content" | "mining" | "feedback") => void;
}

const Analysis = ({ panel, setPanel }: AnalysisProps) => {
  const params = useParams() as { id: string };
  const { id } = params;

  // 👇 this is the key: ensure server and client first render match
  const [isMounted, setIsMounted] = useState(false);
  useEffect(() => {
    setIsMounted(true);
  }, []);

  const {
    data: dataset,
    isLoading: datasetLoading,
    isError: datasetError,
  } = useGetDataset(id);

  const {
    data: header,
    isLoading: headerLoading,
    isError: headerError,
  } = useGetDatasetHeader(id);

  const loading = datasetLoading || headerLoading;
  const error = datasetError || headerError;

  return (
    <div className="flex flex-col h-full space-y-4">
      {panel === "content" && (
        <div className="h-full">
          {/* before mount: render nothing inside to match SSR */}
          {!isMounted ? null : loading ? (
            <ContentPanelSkeleton />
          ) : error ? (
            <div className="text-sm text-red-300">
              Impossible de charger le dataset.
            </div>
          ) : (
            <ContentPanel
              dataset={dataset ?? null}
              header={header ?? null}
              setPanel={setPanel}
            />
          )}
        </div>
      )}

      {panel === "mining" && <PatternSetupPanel header={header ?? null} dataset={dataset ?? null} />}
      {panel === "feedback" && <FeedbackPanel header={header ?? null} />}
    </div>
  );
};
export default Analysis;
