"use client";

import Page from "@/components/page-layout";
import MiningResultView from "./result-view";
import { useParams, useRouter, useSearchParams } from "next/navigation";

const MiningResultPage = () => {
  const params = useParams() as { id: string };
  const searchParams = useSearchParams();
  const router = useRouter();

  const handleNavigation = (panel: "content" | "mining" | "feedback") => {
    const currentParams = new URLSearchParams(searchParams.toString());

    if (panel === "content") {
      currentParams.delete("panel");
      // On content panel, we usually don't need run/algo/file params
      currentParams.delete("run");
      currentParams.delete("algo");
      currentParams.delete("file");
    } else {
      currentParams.set("panel", panel);
    }

    const query = currentParams.toString();
    router.push(`/analysis/${params.id}?${query}`);
  };

  return (
    <Page
      currentPage="analysis-mining"
      onAnalysisButtonClick={handleNavigation}
    >
      <MiningResultView />
    </Page>
  );
};

export default MiningResultPage;
