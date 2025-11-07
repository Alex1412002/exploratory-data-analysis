"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";

/**
 * Deletes dataset-related data from cache (and optionally the backend)
 *
 * Usage:
 * const deleteDataset = useDeleteDataset();
 * deleteDataset.mutate(id);
 */
export const useDeleteDataset = () => {
	const queryClient = useQueryClient();

	return useMutation({
		// mutation function receives the id
		mutationFn: async (id: string) => {
			// 🔹 Optional: call your API to delete the dataset server-side
			// await fetch(`/api/datasets/${id}`, { method: "DELETE" });

			// return id for onSuccess cleanup
			return id;
		},

		onSuccess: (id: string) => {
			queryClient.removeQueries({ queryKey: [`datasets-data-${id}`] });
			queryClient.removeQueries({ queryKey: [`datasets-header-${id}`] });
		},

		onError: (error) => {
			console.error("Failed to delete dataset:", error);
		},
	});
};
