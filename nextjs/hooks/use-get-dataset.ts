// hooks/use-get-dataset.ts
"use client";

import { useQuery } from "@tanstack/react-query";
import { dbGet } from "@/lib/indexed-db";
import type { DatasetData } from "@/app/types/dataset";

// Fonction de récupération de la data depuis IndexedDB
async function fetchDataset(id: string | number): Promise<DatasetData | null> {
	const value = await dbGet<DatasetData>(`datasets-data-${id}`);
	if (!value) console.warn(`No dataset data found in IndexedDB for id ${id}`);
	return value ?? null;
}

export function useGetDataset(id?: string | number) {
	const enabled = typeof window !== "undefined" && !!id;

	return useQuery({
		queryKey: ["dataset-data", id],
		queryFn: () => fetchDataset(id as string | number),
		enabled,
		staleTime: 0, // toujours frais, on refetch si invalidé
	});
}
