// hooks/use-get-dataset-headers.ts
"use client";

import { useQuery } from "@tanstack/react-query";
import type { DatasetHeader } from "@/app/types/dataset";
import { prettyFetch } from "@/lib/pretty-fetch";

async function fetchDatasetHeaders(): Promise<DatasetHeader[]> {
	const data = await prettyFetch<DatasetHeader[]>(
		"/api/datasets/dataset-headers"
	);
	return data;
}

export function useGetDatasetHeaders() {
	return useQuery({
		queryKey: ["dataset-headers"],
		queryFn: fetchDatasetHeaders,
		staleTime: 60 * 1000,
	});
}
