"use client";

import { useEffect, useState } from "react";
import { Button } from "../ui/button";
import { CSVReader } from "./csv-reader";
import { Download } from "lucide-react";
import { DatasetData, DatasetHeader } from "@/app/types/dataset";
import ContentPanelSkeleton from "./content-panel-skeleton";
import DatasetSettings from "./dataset-settings";
import { DatasetSetup } from "./dataset-setup";

type ContentPanelProps = {
	dataset: DatasetData | null;
	header: DatasetHeader | null;
};

export function ContentPanel({ dataset, header }: ContentPanelProps) {
	const [detectedSeparator, setDetectedSeparator] = useState<string | null>(
		null
	);
	const [detectedHeaderLine, setDetectedHeaderLine] = useState<boolean | null>(
		null
	);
	const [firstLine, setFirstLine] = useState<string | null>(null);

	// extraire les colonnes depuis le dataset
	useEffect(() => {
		if (!header || !dataset) return;
		if (header.columns && header.separator) {
			setDetectedSeparator(header.separator);
			setDetectedHeaderLine(header.header_line);
			return;
		}

		if (!dataset?.content) return;

		const lines = dataset.content
			.split(/\r?\n/)
			.filter((l) => l.trim().length > 0);

		if (lines.length === 0) return;

		const sep = detectSeparator(lines[0]);
		const firstLine = lines[0];
		const cols = firstLine.split(sep);
		setDetectedSeparator(sep);
		setFirstLine(lines[0]);
	}, [dataset, header]);

	const downloadDataset = () => {
		if (!dataset) return;
		const blob = new Blob([dataset.content], { type: "text/plain" });
		const url = window.URL.createObjectURL(blob);
		const a = document.createElement("a");
		a.href = url;
		a.download =
			dataset.name + (dataset.extension ? `.${dataset.extension}` : "");
		a.click();
		window.URL.revokeObjectURL(url);
	};

	if (!dataset || !header) {
		return <ContentPanelSkeleton />;
	}

	if (header.data_type === null) {
		return (
			<>
				<DatasetSetup
					header={header}
					detectedSeparator={detectedSeparator}
					detectedHeaderLine={detectedHeaderLine}
					firstLine={firstLine}
				/>
				<ContentPanelSkeleton />
			</>
		);
	}

	return (
		<div className="space-y-4">
			<div className="flex justify-between gap-4">
				<div className="flex gap-4 items-center">
					<div className="text-2xl font-bold">
						{dataset.name}
						{dataset.extension ? `.${dataset.extension}` : ""}
					</div>
					<div className="text-slate-100/60 pt-1">{dataset.size}</div>
					<Button
						className="bg-slate-100/5 hover:bg-slate-100/10"
						onClick={downloadDataset}
					>
						<Download />
					</Button>
				</div>
				<DatasetSettings header={header} />
			</div>

			<CSVReader content={dataset.content} datasetHeader={header} />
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
