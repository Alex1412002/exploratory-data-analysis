import {
	Popover,
	PopoverContent,
	PopoverTrigger,
} from "@/components/ui/popover";
import { Button } from "../ui/button";
import { Checkbox } from "../ui/checkbox";
import { DatasetHeader } from "@/app/types/dataset";
import { useState } from "react";
import { Settings } from "lucide-react";
import { useEditDatasetHeader } from "@/hooks/use-edit-dataset-header";
import {
	Tooltip,
	TooltipContent,
	TooltipTrigger,
} from "@/components/ui/tooltip";

interface DatasetSettingsProps {
	header: DatasetHeader;
}

const DatasetSettings = ({ header }: DatasetSettingsProps) => {
	const [visibleCols, setVisibleCols] = useState<number[]>(
		header.usefulColumns
	);
	const editDatasetHeader = useEditDatasetHeader();
	const toggleColumn = (idx: number, checked: boolean | "indeterminate") => {
		if (checked) {
			setVisibleCols((cols) => [...cols, idx]);
		} else {
			setVisibleCols((cols) => cols.filter((c) => c !== idx));
		}
		editDatasetHeader.mutate({
			...header,
			usefulColumns: checked
				? [...visibleCols, idx]
				: visibleCols.filter((c) => c !== idx),
		});
	};

	const unSelectAll = () => {
		setVisibleCols([]);
		editDatasetHeader.mutate({
			...header,
			usefulColumns: [],
		});
	};

	const selectAll = () => {
		const allCols = header.columns!.map((_, index) => index);
		setVisibleCols(allCols);
		editDatasetHeader.mutate({
			...header,
			usefulColumns: allCols,
		});
	};

	return (
		<Popover>
			<Tooltip>
				<TooltipTrigger asChild>
					<PopoverTrigger asChild>
						<Button className="bg-slate-100/10 hover:bg-slate-100/20 cursor-pointer">
							<Settings />
						</Button>
					</PopoverTrigger>
				</TooltipTrigger>
				<TooltipContent>Paramètres du dataset</TooltipContent>
			</Tooltip>

			<PopoverContent className="w-80 bg-[#303034] pr-4 border border-slate-100/10 mr-4">
				<div className="space-y-2">
					<div className="text-sm font-medium">Colonnes affichées</div>
					<div className="max-h-60 overflow-auto space-y-2">
						{header.columns!.map((col, idx) => (
							<label
								key={idx}
								className="flex items-center gap-2 text-sm cursor-pointer"
							>
								<Checkbox
									checked={visibleCols.includes(idx)}
									onCheckedChange={(checked) => toggleColumn(idx, checked)}
								/>
								<span className="truncate">{col || `Colonne ${idx + 1}`}</span>
							</label>
						))}
					</div>
					<div className="flex gap-2 pt-2">
						<Button
							className="bg-slate-100/10 hover:bg-slate-100/20"
							size="sm"
							onClick={selectAll}
						>
							Tout cocher
						</Button>
						<Button
							className="bg-slate-100/10 hover:bg-slate-100/20"
							size="sm"
							onClick={unSelectAll}
						>
							Tout décocher
						</Button>
					</div>
				</div>
			</PopoverContent>
		</Popover>
	);
};

export default DatasetSettings;
