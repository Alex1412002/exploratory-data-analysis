// hooks/use-add-dataset.ts
"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { dbSet } from "@/lib/indexed-db";
import type { DatasetHeader } from "@/app/types/dataset";

export function useAddDataset() {
	const queryClient = useQueryClient();

	return useMutation({
		// filename + size comme tu avais
		mutationFn: async ({
			filename,
			size,
		}: {
			filename: string;
			size: string;
		}): Promise<DatasetHeader> => {
			if (typeof window === "undefined") {
				// on retourne un header “vide” juste pour le type
				return {
					type: "header",
					id: 0,
					name: filename,
					extension: "",
					uploaded_at: new Date().toISOString(),
					size,
					header_line: null,
					data_type: null,
					columns: null,
					separator: null,
					useful_columns: [],
				};
			}

			const id = Date.now();

			// extension
			const match = filename.match(/\.([^.]+)$/);
			const extension = match ? match[1].toLowerCase() : "";

			// nom sans extension
			const name = filename.replace(/\.[^/.]+$/, "");

			const uploaded_at = new Date().toISOString();

			const header: DatasetHeader = {
				type: "header",
				id,
				name,
				extension,
				uploaded_at,
				size,
				header_line: null,
				data_type: null,
				columns: null,
				separator: null,
				useful_columns: [], // important pour éviter les undefined
			};

			await dbSet(`datasets-header-${id}`, header);

			return header;
		},

		onSuccess: (newHeader) => {
			// 1) on invalide la liste
			queryClient.invalidateQueries({ queryKey: ["dataset-headers"] });
			// 2) on met aussi le détail directement en cache (optionnel mais cool)
			queryClient.setQueryData(["dataset-header", newHeader.id], newHeader);
		},
	});
}
