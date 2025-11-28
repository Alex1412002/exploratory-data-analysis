"use client";

import { useEffect, useState } from "react";
import { Button } from "../ui/button";
import DataViewer from "./data-reader";
import { Download } from "lucide-react";
import { DatasetData, DatasetHeader } from "@/app/types/dataset";
import ContentPanelSkeleton from "./content-panel-skeleton";
import DatasetSettings from "./dataset-settings";
import { DatasetSetup } from "./dataset-setup";
import { Tooltip, TooltipContent, TooltipTrigger } from "../ui/tooltip";
import PreprocessingButton from "./preprocessing-button";
import { Badge } from "../ui/badge";

type ContentPanelProps = {
	dataset: DatasetData | null;
	header: DatasetHeader | null;
	setPanel: (panel: "mining" | "content") => void;
};

export function ContentPanel({ dataset, header, setPanel }: ContentPanelProps) {
	const [detectedSeparator, setDetectedSeparator] = useState<string | null>(
		null
	);
	const [detectedHeaderLine, setDetectedHeaderLine] = useState<boolean | null>(
		null
	);
	const [firstLine, setFirstLine] = useState<string | null>(null);
	const [firstFiveLines, setFirstFiveLines] = useState<string[] | null>(null);
	const [settingsOpen, setSettingsOpen] = useState(false);
	const [settingsTab, setSettingsTab] = useState("columns");

	// extraire les colonnes depuis le dataset
	useEffect(() => {
		if (!header || !dataset) return;
		if (header.columns && header.separator) {
			setDetectedSeparator(header.separator);
			setDetectedHeaderLine(header.headerLine);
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
		setFirstFiveLines(lines.slice(0, 5));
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
					firstLine={firstLine}
					firstFiveLines={firstFiveLines}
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
					<div className="flex gap-x-2">
						<Badge>{header.data_type}</Badge>
						<Badge>{header.file_type}</Badge>
					</div>
					<Tooltip>
						<TooltipTrigger asChild>
							<Button
								className="bg-slate-100/5 hover:bg-slate-100/10"
								onClick={downloadDataset}
							>
								<Download />
							</Button>
						</TooltipTrigger>
						<TooltipContent>Télécharger le dataset</TooltipContent>
					</Tooltip>
					<PreprocessingButton
						header={header}
						setSettingsOpen={setSettingsOpen}
						setSettingsTab={setSettingsTab}
						setPanel={setPanel}
					/>
				</div>
				<DatasetSettings
					header={header}
					open={settingsOpen}
					setOpen={setSettingsOpen}
					settingsTab={settingsTab}
					setSettingsTab={setSettingsTab}
				/>
			</div>

			<DataViewer content={dataset.content} datasetHeader={header} />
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
