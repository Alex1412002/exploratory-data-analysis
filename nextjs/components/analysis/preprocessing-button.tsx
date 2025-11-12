import { DatasetHeader } from "@/app/types/dataset";
import { Button } from "../ui/button";

interface PreprocessingButtonProps {
	header: DatasetHeader;
}

const PreprocessingButton = ({ header }: PreprocessingButtonProps) => {
	const preprocessingStatus = header.preprocessing;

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
			<Button className="bg-slate-100/10 hover:bg-slate-100/20">
				Démarrer le prétraitement
			</Button>
		);
	}
};

export default PreprocessingButton;
