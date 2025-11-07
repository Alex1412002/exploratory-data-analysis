"use client";

import Page from "@/components/page_layout";
import Datasets from "./datasets";

const DatasetsPage = () => {
	return (
		<Page currentPage="datasets">
			<Datasets />
		</Page>
	);
};

export default DatasetsPage;
