"use client";

import Page from "@/components/page_layout";
import Analysis from "./analysis";
import { useState } from "react";


const AnalysisPage = () => {
	const [panel, setPanel] = useState<"content" | "insights" | "patternsetup">(
		"content"
	);
	return (
		<Page
			currentPage={"analysis-" + panel}
			onAnalysisButtonClick={setPanel}
		>
			<Analysis panel={panel} />
		</Page>
	);
};

export default AnalysisPage;

