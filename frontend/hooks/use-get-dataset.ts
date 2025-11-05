// hooks/use-get-dataset.ts
"use client";

import { useEffect, useState } from "react";
import { dbGet } from "@/lib/indexed-db";

type DatasetData = {
	id: number;
	name: string;
	content: string;
};

export function useGetDataset(id?: string | number) {
	const [dataset, setDataset] = useState<DatasetData | null>(null);

	useEffect(() => {
		if (!id || typeof window === "undefined") return;

		let isMounted = true;

		const load = async () => {
			const data = await dbGet<DatasetData>(`datasets-data-${id}`);
			if (isMounted) {
				setDataset(data);
			}
		};

		load();

		return () => {
			isMounted = false;
		};
	}, [id]);

	return dataset;
}
