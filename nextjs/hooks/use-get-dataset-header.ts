// hooks/use-get-dataset-header.ts
"use client";

import { useQuery } from "@tanstack/react-query";
import { dbGet } from "@/lib/indexed-db";
import type { DatasetHeader } from "@/app/types/dataset";

async function fetchDatasetHeader(
	id: string | number
): Promise<DatasetHeader | null> {
	if (typeof window === "undefined") return null;

	const value = await dbGet<DatasetHeader>(`datasets-header-${id}`);
	if (value && value.type === "header") {
		return value;
	}
	return null;
}

export function useGetDatasetHeader(id?: string | number) {
	const enabled = typeof window !== "undefined" && !!id;

	return useQuery({
		queryKey: ["dataset-header"],
		queryFn: () => fetchDatasetHeader(id as string | number),
		enabled,
		staleTime: 0, // toujours revalidé si invalidé
	});
}
