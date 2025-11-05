"use client";

import { useCallback } from "react";
import { dbSet } from "@/lib/indexed-db";

export function useAddDataset() {
	const addDataset = useCallback(async (filename: string, size: string) => {
		if (typeof window === "undefined") return null;

		const id = Date.now();

		// Récupère l'extension (en minuscule)
		const match = filename.match(/\.([^.]+)$/);
		const extension = match ? match[1].toLowerCase() : "";

		// Supprime l'extension du nom
		const name = filename.replace(/\.[^/.]+$/, "");

		const uploaded_at = new Date().toISOString();

		const header = {
			type: "header" as const,
			id,
			name,
			extension,
			uploaded_at,
			size,
		};

		await dbSet(`datasets-header-${id}`, header);

		return header;
	}, []);

	return addDataset;
}
