import { useQuery } from "@tanstack/react-query";
import { dbGetAll } from "@/lib/indexed-db";
import type { DatasetHeader } from "@/app/types/dataset";

async function fetchDatasetHeaders(): Promise<DatasetHeader[]> {
	if (typeof window === "undefined") return [];

	const all = await dbGetAll();

	const headers = all.filter(
		(item): item is DatasetHeader =>
			item && typeof item === "object" && item.type === "header"
	);

	headers.sort((a, b) => {
		const da = a.uploaded_at ? new Date(a.uploaded_at).getTime() : 0;
		const db = b.uploaded_at ? new Date(b.uploaded_at).getTime() : 0;
		return db - da;
	});

	return headers;
}

export function useGetDatasetHeaders() {
	return useQuery({
		queryKey: ["dataset-headers"],
		queryFn: fetchDatasetHeaders,
		// tu peux rallonger si tu ne veux pas refetch tout le temps
		staleTime: 0,
	});
}
