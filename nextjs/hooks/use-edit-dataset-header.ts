// hooks/use-edit-dataset-header.ts
"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { dbSet } from "@/lib/indexed-db";
import type { DatasetHeader } from "@/app/types/dataset";

/**
 * Hook React Query pour modifier un header existant dans IndexedDB.
 *
 * Exemple :
 * const { mutate: editHeader } = useEditDatasetHeader();
 * editHeader({ ...header, name: "Nouveau nom" });
 */
export function useEditDatasetHeader() {
	const queryClient = useQueryClient();

	return useMutation({
		mutationFn: async (header: DatasetHeader) => {
			if (typeof window === "undefined") return header;
			if (!header?.id) throw new Error("Header invalide");

			const updatedHeader: DatasetHeader = {
				...header,
				type: "header",
			};

			await dbSet(`datasets-header-${header.id}`, updatedHeader);
			return updatedHeader;
		},

		onSuccess: (updatedHeader) => {
			// 🧠 Invalider les caches liés
			queryClient.invalidateQueries({
				queryKey: ["dataset-header"],
			});
			queryClient.invalidateQueries({ queryKey: ["dataset-headers"] }); // liste globale
		},
	});
}
