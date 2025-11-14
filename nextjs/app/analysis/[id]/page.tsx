"use client";

import Page from "@/components/page-layout";
import Analysis from "./analysis";
import { useState } from "react";

const AnalysisPage = () => {
	const [panel, setPanel] = useState<"content" | "mining">("content");
	return (
		<Page currentPage={"analysis-" + panel} onAnalysisButtonClick={setPanel}>
			<Analysis panel={panel} setPanel={setPanel} />
		</Page>
	);
};

export default AnalysisPage;
