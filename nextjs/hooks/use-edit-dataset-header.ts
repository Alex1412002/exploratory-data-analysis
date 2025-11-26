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
	isPPsettedup: boolean;
	min_length: number;
	remove_duplicates: boolean;
	remove_missing: boolean;
	normalize_names: boolean;
	group_by_columns: string;
	item_column: string;
	order_by_column: string;
	max_sequence_length: number;
	file_type?: string;
};

export type { EditDatasetHeaderInput };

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
						preprocessing: input.preprocessing,
						isPPsettedup: input.isPPsettedup,
						min_length: input.min_length,
						remove_duplicates: input.remove_duplicates,
						remove_missing: input.remove_missing,
						normalize_names: input.normalize_names,
						group_by_columns: input.group_by_columns,
						item_column: input.item_column,
						order_by_column: input.order_by_column,
						max_sequence_length: input.max_sequence_length,
						file_type: input.file_type,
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
