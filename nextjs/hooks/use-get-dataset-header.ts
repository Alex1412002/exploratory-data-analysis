"use client";

import { useQuery } from "@tanstack/react-query";
import type { DatasetHeader } from "@/app/types/dataset";
import { prettyFetch } from "@/lib/pretty-fetch";

async function fetchDatasetHeader(id: string): Promise<DatasetHeader> {
	// prettyFetch renvoie déjà le JSON, pas un Response
	const data = await prettyFetch<DatasetHeader>(
		"/api/datasets/dataset-headers",
		{
			method: "POST",
			body: { id },
		}
	);

	return data;
}

export function useGetDatasetHeader(id?: string) {
	return useQuery({
		queryKey: ["dataset-header", id],
		queryFn: () => fetchDatasetHeader(id!),
		enabled: !!id,
		staleTime: 60 * 1000, // 1 minute
	});
}
