"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { dbSet } from "@/lib/indexed-db";
import { prettyFetch } from "@/lib/pretty-fetch";
import type { DatasetHeader } from "@/app/types/dataset";

type EditDatasetHeaderInput = {
	id: string;
	name?: string;
	columns?: string[] | null;
	headerLine: boolean | null;
	usefulColumns?: number[] | null;
	data_type?: string | null;
	separator?: string | null;
	preprocessing?: string | null;
};

export function useEditDatasetHeader() {
	const queryClient = useQueryClient();

	return useMutation({
		mutationFn: async (input: EditDatasetHeaderInput) => {
			// appel API
			const updated = await prettyFetch<DatasetHeader>(
				"/api/datasets/dataset-headers",
				{
					method: "PUT",
					body: {
						id: input.id,
						name: input.name,
						columns: input.columns ?? undefined,
						headerLine: input.headerLine,
						usefulColumns: input.usefulColumns ?? undefined,
						data_type: input.data_type,
						separator: input.separator,
					},
				}
			);

			// miroir IndexedDB (optionnel)
			if (typeof window !== "undefined") {
				const frontHeader = {
					...updated,
					type: "header",
					uploaded_at: updated.createdAt ?? new Date().toISOString(),
				} as unknown as DatasetHeader;

				await dbSet(`datasets-header-${updated.id}`, frontHeader);
			}

			return updated;
		},

		onSuccess: (updated) => {
			// met à jour le détail
			queryClient.setQueryData(["dataset-header", updated.id], updated);
			// et la liste
			queryClient.invalidateQueries({ queryKey: ["dataset-headers"] });
		},
	});
}
