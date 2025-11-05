"use client";

import Page from "@/components/page_layout";
import { useGetDataset } from "@/hooks/use-get-dataset";
import { useParams } from "next/navigation";
import { useState } from "react";
import { ContentPanel } from "@/components/analysis/content-panel";

const AnalysisPage = () => {
	const params = useParams() as { id: string };
	const { id } = params;
	const [panel, setPanel] = useState<"content" | "insights">("content");
	const dataset = useGetDataset(id);

	return (
		<Page
			currentPage={"analysis-" + panel}
			onContentClick={() => setPanel("content")}
		>
			{panel === "content" && <ContentPanel dataset={dataset} />}
			{panel === "insights" && <div>Insights (à faire)</div>}
		</Page>
	);
};

export default AnalysisPage;
