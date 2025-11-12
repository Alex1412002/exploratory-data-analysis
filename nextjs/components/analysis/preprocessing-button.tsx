import { DatasetHeader } from "@/app/types/dataset";
import { Button } from "../ui/button";

interface PreprocessingButtonProps {
	header: DatasetHeader;
	setSettingsOpen: (state: boolean) => void;
	setSettingsTab: (tab: string) => void;
}

const PreprocessingButton = ({
	header,
	setSettingsOpen,
	setSettingsTab,
}: PreprocessingButtonProps) => {
	const preprocessingStatus = header.preprocessing;

	const handleClick = () => {
		setSettingsTab("preprocessing");
		setSettingsOpen(true);
	};

	if (preprocessingStatus === "IN_PROGRESS") {
		return (
			<Button disabled className="bg-slate-100/10 cursor-not-allowed">
				Prétraitement en cours...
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
