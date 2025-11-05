"use client";

import { useEffect, useState } from "react";
import { Button } from "../ui/button";
import { CSVReader } from "./csv-reader";
import {
	Popover,
	PopoverContent,
	PopoverTrigger,
} from "@/components/ui/popover";
import { Checkbox } from "../ui/checkbox";

type ContentPanelProps = {
	dataset: {
		id: number;
		name: string;
		content: string;
		type?: string;
		extension?: string;
		size?: string;
	} | null;
};

export function ContentPanel({ dataset }: ContentPanelProps) {
	const [columns, setColumns] = useState<string[]>([]);
	const [visibleCols, setVisibleCols] = useState<number[]>([]);

	// extraire les colonnes depuis le dataset
	useEffect(() => {
		if (!dataset?.content) return;

		const lines = dataset.content
			.split(/\r?\n/)
			.filter((l) => l.trim().length > 0);

		if (lines.length === 0) return;

		const sep = detectSeparator(lines[0]);
		const header = lines[0].split(sep);

		setColumns(header);
		// toutes visibles par défaut
		setVisibleCols(header.map((_, idx) => idx));
	}, [dataset]);

	if (!dataset) {
		return <p>Chargement du dataset...</p>;
	}

	const toggleColumn = (index: number, checked: boolean | string) => {
		if (checked) {
			// on ajoute la colonne
			setVisibleCols((prev) =>
				prev.includes(index) ? prev : [...prev, index].sort((a, b) => a - b)
			);
		} else {
			// on retire la colonne
			setVisibleCols((prev) => prev.filter((i) => i !== index));
		}
	};

	return (
		<div className="space-y-4">
			<div className="flex justify-between gap-4">
				<div className="flex gap-4 items-center">
					<div className="text-2xl font-bold">
						{dataset.name}
						{dataset.extension ? `.${dataset.extension}` : ""}
					</div>
					<div className="text-slate-100/60 pt-1">{dataset.size}</div>
				</div>
				<Popover>
					<PopoverTrigger asChild>
						<Button className="bg-slate-100/10 hover:bg-slate-100/20">
							Sélectionner colonnes
						</Button>
					</PopoverTrigger>
					<PopoverContent className="w-80 bg-[#303034] pr-4">
						<div className="space-y-2">
							<div className="text-sm font-medium">Colonnes affichées</div>
							<div className="max-h-60 overflow-auto space-y-2">
								{columns.map((col, idx) => (
									<label
										key={idx}
										className="flex items-center gap-2 text-sm cursor-pointer"
									>
										<Checkbox
											checked={visibleCols.includes(idx)}
											onCheckedChange={(checked) => toggleColumn(idx, checked)}
										/>
										<span className="truncate">
											{col || `Colonne ${idx + 1}`}
										</span>
									</label>
								))}
							</div>
							<div className="flex gap-2 pt-2">
								<Button
									variant="ghost"
									size="sm"
									onClick={() =>
										setVisibleCols(columns.map((_, index) => index))
									}
								>
									Tout
								</Button>
								<Button
									variant="ghost"
									size="sm"
									onClick={() => setVisibleCols([])}
								>
									Rien
								</Button>
							</div>
						</div>
					</PopoverContent>
				</Popover>
			</div>

			<CSVReader content={dataset.content} visibleColumns={visibleCols} />
		</div>
	);
}

// petit utilitaire local (le même que dans le csv-reader)
function detectSeparator(sample: string): string {
	const candidates = [",", ";", "\t", "|"];
	let best = ",";
	let bestCount = -1;

	for (const sep of candidates) {
		const count = sample.split(sep).length;
		if (count > bestCount) {
			bestCount = count;
			best = sep;
		}
	}

	return best;
}
