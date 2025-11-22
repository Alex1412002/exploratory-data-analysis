"use client";

import Page from "@/components/page-layout";
import Analysis from "./analysis";
import { useMemo } from "react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";

const AnalysisPage = () => {
  const searchParams = useSearchParams();
  const router = useRouter();
  const pathname = usePathname();

  const panel = useMemo<"content" | "mining" | "feedback">(() => {
    const p = searchParams.get("panel");
    if (p === "mining") return "mining";
    if (p === "feedback") return "feedback";
    return "content";
  }, [searchParams]);

  const handlePanelChange = (nextPanel: "content" | "mining" | "feedback") => {
    const params = new URLSearchParams(searchParams.toString());
    if (nextPanel === "content") {
      params.delete("panel");
    } else {
      params.set("panel", nextPanel);
    }
    const query = params.toString();
    const target = query ? `${pathname}?${query}` : pathname;
    router.replace(target, { scroll: false });
  };

  return (
    <Page
      currentPage={"analysis-" + panel}
      onAnalysisButtonClick={handlePanelChange}
    >
      <Analysis panel={panel} setPanel={handlePanelChange} />
    </Page>
  );
};

export default AnalysisPage;
