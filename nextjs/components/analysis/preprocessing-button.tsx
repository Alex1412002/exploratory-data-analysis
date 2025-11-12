import { DatasetHeader } from "@/app/types/dataset";
import { Button } from "../ui/button";
import { useState } from "react";

interface PreprocessingButtonProps {
	header: DatasetHeader;
	setSettingsOpen: (state: boolean) => void;
	setSettingsTab: (tab: string) => void;
}

const process = async (id: string) => {
	const response = await fetch("/api/preprocess/clean", {
		method: "POST",
		headers: {
			"Content-Type": "application/json",
		},
		body: JSON.stringify({ id }),
	});
	if (!response.ok) {
		throw new Error(`Error: ${response.statusText}`);
	}
	const data = await response.json();
	console.log("Preprocessing started:", data);
	return data;
};

const PreprocessingButton = ({
	header,
	setSettingsOpen,
	setSettingsTab,
}: PreprocessingButtonProps) => {
	const [progress, setProgress] = useState("Nettoyage en cours...");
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
		process(header.id);
	};

	if (preprocessingStatus === "IN_PROGRESS") {
		return (
			<Button disabled className="bg-slate-100/10 cursor-not-allowed">
				{progress}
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
