// hooks/use-upload-dataset.ts
"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { dbSet } from "@/lib/indexed-db";
import { prettyFetch } from "@/lib/pretty-fetch";

type ClientHeader = {
	type: "header";
	id: string;
	name: string;
	extension: string;
	uploaded_at: string;
	size: string;
	header_line: null;
	data_type: null;
	columns: null;
	separator: null;
	usefulColumns: string[];
};

export function useUploadDataset() {
	const queryClient = useQueryClient();

	return useMutation({
		mutationFn: async ({ file }: { file: File }) => {
			// 1) lire le fichier en texte
			const content = await file.text();

			// on extrait les infos de base
			const match = file.name.match(/\.([^.]+)$/);
			const extension = match ? match[1].toLowerCase() : "";
			const name = file.name.replace(/\.[^/.]+$/, "");
			const uploaded_at = new Date().toISOString();

			// 2) on envoie au serveur
			const json = await prettyFetch<{
				header: {
					id: string;
					name: string;
					extension: string;
					size: number;
					s3Key: string;
				};
			}>("/api/datasets/upload", {
				method: "POST",
				body: {
					header: {
						name,
						extension,
						size: file.size,
						usefulColumns: [],
					},
					content,
					filename: file.name,
				},
			});

			const serverId = json.header.id; // ✅ l’id qui vient de Postgres

			// 3) on construit le header “front” AVEC l’id serveur
			const clientHeader: ClientHeader = {
				type: "header",
				id: serverId,
				name,
				extension,
				uploaded_at,
				size: formatBytes(file.size),
				header_line: null,
				data_type: null,
				columns: null,
				separator: null,
				usefulColumns: [],
			};

			// 4) on stocke en IndexedDB avec l’id serveur
			await dbSet(`datasets-header-${serverId}`, clientHeader);
			await dbSet(`datasets-data-${serverId}`, {
				type: "data",
				id: serverId,
				name: clientHeader.name,
				extension: clientHeader.extension,
				content,
				size: clientHeader.size,
			});

			return {
				localHeader: clientHeader,
				serverHeader: json.header,
			};
		},

		onSuccess: (result) => {
			const { localHeader } = result;
			// on invalide la liste
			queryClient.invalidateQueries({ queryKey: ["dataset-headers"] });
			// et on met le détail en cache
			queryClient.setQueryData(["dataset-header", localHeader.id], localHeader);
		},
	});
}

function formatBytes(bytes: number) {
	if (bytes === 0) return "0 B";
	const k = 1024;
	const sizes = ["B", "KB", "MB", "GB"];
	const i = Math.floor(Math.log(bytes) / Math.log(k));
	return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
}
