import { DatasetHeader } from "@/app/types/dataset";
import { Button } from "../ui/button";
import { useState } from "react";
import { prettyFetch } from "@/lib/pretty-fetch";

interface PreprocessingButtonProps {
	header: DatasetHeader;
	setSettingsOpen: (state: boolean) => void;
	setSettingsTab: (tab: string) => void;
}

const process = async (
	header: DatasetHeader,
	setProgress: (state: string) => void
) => {
	setProgress("clean");
	const data_clean = await prettyFetch("/api/preprocess/clean", {
		method: "POST",
		headers: {
			"Content-Type": "application/json",
		},
		body: { id: header.id },
	});
	if (data_clean.error) {
		console.error("Preprocessing error:", data_clean.error);
		return;
	}
	setProgress("aggregate");
	const data_aggregate = await prettyFetch("/api/preprocess/aggregate", {
		method: "POST",
		headers: {
			"Content-Type": "application/json",
		},
		body: { id: header.id, cleaned_file_path: data_clean.cleaned_file_path },
	});
	if (data_aggregate.error) {
		console.error("Preprocessing error:", data_aggregate.error);
		return;
	}
	if (header.data_type === "transactionnel") {
		setProgress("binarize");
		const data_binarize = await prettyFetch("/api/preprocess/binarize", {
			method: "POST",
			headers: {
				"Content-Type": "application/json",
			},
			body: { id: header.id, aggregated_file_path: data_aggregate.aggregated_file_path },
		})

	}

	return data_aggregate;
};

const PreprocessingButton = ({
	header,
	setSettingsOpen,
	setSettingsTab,
}: PreprocessingButtonProps) => {
	const [progress, setProgress] = useState("default");
	const preprocessingStatus = header.preprocessing;

	const handleClick = () => {
		if (
			header.group_by_columns === "none" ||
			(header.data_type === "sequenciel" && header.group_by_columns === "none")
		) {
			setSettingsTab("preprocessing");
			setSettingsOpen(true);
			return;
		}
		process(header, setProgress);
	};

	if (progress === "clean") {
		return (
			<Button disabled className="bg-slate-100/10 cursor-not-allowed">
				{"Nettoyage en cours..."}
			</Button>
		);
	} else if (progress === "aggregate") {
		return (
			<Button disabled className="bg-slate-100/10 cursor-not-allowed">
				{"Aggregation en cours..."}
			</Button>
		);
	} else if (preprocessingStatus === "DONE") {
		return <></>;
	} else {
		return (
			<Button
				className="bg-slate-100/10 hover:bg-slate-100/20"
				onClick={handleClick}
			>
				Démarrer le prétraitement
			</Button>
		);
	}
};

export default PreprocessingButton;
