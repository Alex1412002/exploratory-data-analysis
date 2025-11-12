// hooks/use-delete-dataset.ts
"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { prettyFetch } from "@/lib/pretty-fetch";
import { dbDelete } from "@/lib/indexed-db"; // adapte le nom si c'est dbDel / dbRemove

export function useDeleteDataset() {
	const queryClient = useQueryClient();

	return useMutation({
		mutationFn: async (id: string) => {
			// 1) appel API
			await prettyFetch("/api/datasets/dataset-headers", {
				method: "DELETE",
				body: { id },
			});

			// 2) supprimer du cache IndexedDB
			if (typeof window !== "undefined") {
				try {
					await dbDelete(`datasets-header-${id}`);
					await dbDelete(`datasets-data-${id}`);
				} catch (err) {
					console.warn("Failed to delete from IndexedDB", err);
				}
			}

			return id;
		},

		onSuccess: (id) => {
			// 3) invalider la liste
			queryClient.invalidateQueries({ queryKey: ["dataset-headers"] });
			// 4) enlever le détail du cache
			queryClient.removeQueries({ queryKey: ["dataset-header", id] });
			queryClient.removeQueries({ queryKey: ["dataset-data", id] });
		},
	});
}
