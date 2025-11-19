"use client";

import Page from "@/components/page-layout";
import MiningResultView from "./result-view";

const MiningResultPage = () => {
  return (
    <Page currentPage="analysis-mining">
      <MiningResultView />
    </Page>
  );
};

export default MiningResultPage;
