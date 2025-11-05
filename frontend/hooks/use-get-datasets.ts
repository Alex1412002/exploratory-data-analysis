// hooks/use-get-datasets.ts
"use client";

import { useEffect, useState } from "react";
import { dbGetAll } from "@/lib/indexed-db";

type DatasetHeader = {
	type: "header";
	id: number;
	name: string;   
	uploaded_at?: string;
};

export function useGetDatasets() {
	const [datasets, setDatasets] = useState<DatasetHeader[]>([]);

	useEffect(() => {
		let isMounted = true;

		const load = async () => {
			if (typeof window === "undefined") return;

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

			if (isMounted) {
				setDatasets(headers);
			}
		};

		load();

		return () => {
			isMounted = false;
		};
	}, []);

	return datasets;
}
