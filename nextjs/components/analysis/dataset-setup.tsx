"use client";

import { useEffect, useMemo, useState } from "react";
import {
	Dialog,
	DialogContent,
	DialogHeader,
	DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { motion, AnimatePresence } from "framer-motion";
import { useEditDatasetHeader } from "@/hooks/use-edit-dataset-header";
import type { DatasetHeader } from "@/app/types/dataset";
import { useRouter } from "next/navigation";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../ui/select";
import { cn } from "@/lib/utils";

interface DatasetSettingsProps {
	header: DatasetHeader;
	detectedSeparator: string | null;
	firstLine: string | null;
	firstFiveLines: string[] | null;
}

const STEP_VARIANTS = {
	initial: { opacity: 0, x: 40 },
	animate: { opacity: 1, x: 0 },
	exit: { opacity: 0, x: -40 },
};

type Step = 0 | 1 | 2 | 3 | 4; // +1 étape

const headersIndicators = [
	"id",
	"name",
	"age",
	"first_name",
	"last_name",
	"email",
	"date",
	"country",
	"city",
	"region",
	"state",
	"zipcode",
];

const dataIndicators = ["null", "no", "yes", "true", "false", "0", "1"];

export const isFirstLineHeader = (
	firstLine: string,
	firstFiveLines: string[] | null,
	separator: string
): boolean => {
	if (!firstLine) return false;

	const firstCols = firstLine
		.split(separator)
		.map((c) => c.trim().toLowerCase());
	const nbCols = firstCols.length;

	if (firstCols.some((col) => headersIndicators.includes(col))) return true;
	if (firstCols.some((col) => dataIndicators.includes(col))) return false;

	const numberPattern = /^-?\d+(\.\d+)?$/;
	const numberCount = firstCols.filter((c) => numberPattern.test(c)).length;
	if (numberCount > 0) return false;

	if (firstFiveLines && firstFiveLines.length > 1) {
		const dataLines = firstFiveLines.slice(1);
		const dataSamples = dataLines
			.map((line) => line.split(separator).map((v) => v.trim().toLowerCase()))
			.filter((cols) => cols.length === nbCols);

		if (dataSamples.length > 0) {
			const isNumeric = (val: string) => numberPattern.test(val);
			const firstNumericRatio = firstCols.filter(isNumeric).length / nbCols;

			const dataNumericRatioAvg =
				dataSamples
					.map((cols) => cols.filter(isNumeric).length / nbCols)
					.reduce((a, b) => a + b, 0) / dataSamples.length;

			if (dataNumericRatioAvg - firstNumericRatio > 0.4) return true;
			if (Math.abs(dataNumericRatioAvg - firstNumericRatio) < 0.1) return false;
		}
	}

	const looksLikeHeader = firstCols.every(
		(col) => /^[a-zA-Z0-9 _-]+$/.test(col) && col.length > 0 && col.length < 50
	);

	return looksLikeHeader;
};

export const DatasetSetup = ({
	header,
	detectedSeparator,
	firstLine,
	firstFiveLines,
}: DatasetSettingsProps) => {
	const editHeader = useEditDatasetHeader();
	const [open, setOpen] = useState(false);
	const router = useRouter();
	// étapes
	const [step, setStep] = useState<Step>(0);

	// NEW : choix du type
	const [datasetType, setDatasetType] = useState<
		"transactionnel" | "sequentiel"
	>(
		(header.data_type as any) === "sequentiel" ? "sequentiel" : "transactionnel"
	);

	const [fileType, setFileType] = useState<
		"csv" | "spmf"
	>(header.file_type as any);

	const handleFileTypeChange = (value: string) => {
		const dt = value.split("|")[0]
		const ft = value.split("|")[1]
		setDatasetType(dt as "transactionnel" | "sequentiel");
		setFileType(ft as "csv" | "spmf");
	};

    const handleSeparatorChange = (value: string) => {
        const val = value === "\\t" ? "\t" : value;
        setSeparator(val);
    }; 

	// normalise le séparateur détecté
	const initialSeparator =
		detectedSeparator === "\\t" ? "\t" : detectedSeparator || ",";

	const [separator, setSeparator] = useState<string>(initialSeparator);
	const [hasHeader, setHasHeader] = useState<boolean>(false);
	const [detectedHeaderLine, setDetectedHeaderLine] = useState<boolean>(false);
	const [wantsToCreateHeader, setWantsToCreateHeader] =
		useState<boolean>(false);

	// 1) on découpe la 1e ligne selon le séparateur actuel
	const rawColumns = useMemo(() => {
		if (!firstLine) return [];
		return firstLine.split(separator).map((c) => c.trim());
	}, [firstLine, separator]);

	// 2) état éditable
	const [columns, setColumns] = useState<string[]>([]);
	const [usefulColumns, setUsefulColumns] = useState<number[]>([]);

	// ouverture auto
	useEffect(() => {
		const timer = setTimeout(() => setOpen(true), 20);
		return () => clearTimeout(timer);
	}, []);

	// réinit si séparateur ou header change
	useEffect(() => {
		if (rawColumns.length > 0) {
			if (hasHeader) {
				setColumns(rawColumns);
			} else {
				setColumns(
					rawColumns.map((_, idx) => `col ${String.fromCharCode(65 + idx)}`)
				);
			}
			setUsefulColumns(rawColumns.map((_, idx) => idx));
		}
	}, [rawColumns, hasHeader]);

	// ⚠️ la détection du header se fait maintenant à l'étape 2
	useEffect(() => {
		if (step !== 2) return;
		const predict = isFirstLineHeader(
			firstLine || "",
			firstFiveLines,
			separator
		);
		setDetectedHeaderLine(predict);
		setHasHeader(predict);
	}, [step]); // eslint-disable-line react-hooks/exhaustive-deps

	const handleToggleUseful = (index: number, checked: boolean | string) => {
		if (checked) {
			setUsefulColumns((prev) =>
				prev.includes(index) ? prev : [...prev, index].sort((a, b) => a - b)
			);
		} else {
			setUsefulColumns((prev) => prev.filter((i) => i !== index));
		}
	};

	const handleChangeColumnName = (index: number, value: string) => {
		setColumns((prev) => {
			const next = [...prev];
			next[index] = value;
			return next;
		});
	};

	const goNext = () => {

		setStep((s) => (s === 4 ? 4 : ((s + 1) as Step)))
	};
	const goPrev = () => setStep((s) => (s === 0 ? 0 : ((s - 1) as Step)));

	const handleFinish = async () => {
		const finalHeader: DatasetHeader = {
			...header,
			type: "header",
			separator: separator,
			headerLine: hasHeader,
			columns: columns.length ? columns : null,
			usefulColumns: usefulColumns ?? [],
			data_type: datasetType,
			file_type: fileType,
		};

		await editHeader.mutateAsync(finalHeader);
		setOpen(false);
	};

	const renderFirstLine = () => {
		if (!firstLine) return null;
		return (
			<div className="mt-1 flex flex-wrap gap-1">
				{firstLine.split(separator).map((cell, idx) => (
					<span
						key={idx}
						className="px-2 py-1 bg-slate-100/5 rounded text-slate-100/90"
					>
						{cell}
					</span>
				))}
			</div>
		);
	};

	return (
		<Dialog open={open} onOpenChange={setOpen}>
			<DialogContent
				className="sm:max-w-4xl w-full bg-[#1f1f21] border-slate-100/10 flex flex-col max-h-[80vh]"
				onInteractOutside={(e) => {
					e.preventDefault();
				}}
				onEscapeKeyDown={(e) => e.preventDefault()}
				showCloseButton={false}
			>
				<DialogHeader className="pb-2">
					<DialogTitle className="text-lg">
						Première configuration du dataset
					</DialogTitle>
					<p className="text-sm text-slate-200/60">
						C&apos;est la première fois que vous interagissez avec ce dataset.
						On vérifie quelques points pour améliorer l&apos;analyse.
					</p>
				</DialogHeader>

				{/* steps indicator (5 steps now) */}
				<div className={cn("flex gap-2 mb-4", fileType === "spmf" && "opacity-0")}>
					{[0, 1, 2, 3, 4].map((i) => (
						<div
							key={i}
							className={`h-1 flex-1 rounded-full transition-colors ${
								i <= step ? "bg-slate-100" : "bg-slate-100/10"
							}`}
						/>
					))}
				</div>

				<div className="relative flex-1 overflow-y-auto pr-2">
					<AnimatePresence mode="wait">
						{/* Étape 0 : type */}
						{step === 0 && (
							<motion.div
								key="step-0"
								variants={STEP_VARIANTS}
								initial="initial"
								animate="animate"
								exit="exit"
								transition={{ duration: 0.2 }}
								className="space-y-3"
							>
								<h2 className="font-medium text-slate-50">
									Étape 1 : Type de dataset
								</h2>
								<p className="text-sm text-slate-200/60">
									Choisissez le type d&apos;analyse principal.
								</p>

								<Select onValueChange={handleFileTypeChange}>
									<SelectTrigger className="bg-[#303034] border border-slate-100/10">
										<SelectValue placeholder="Sélectionnez" />
									</SelectTrigger>
									<SelectContent className="bg-[#303034] border border-slate-100/10">
										<SelectItem value="transactionnel|csv" className="hover:bg-slate-100/10">Transactionnel CSV</SelectItem>
										<SelectItem value="transactionnel|spmf" className="hover:bg-slate-100/10">Transactionnel SPMF</SelectItem>
										<SelectItem value="sequentiel|csv" className="hover:bg-slate-100/10">Séquentiel CSV</SelectItem>
										<SelectItem value="sequentiel|spmf" className="hover:bg-slate-100/10">Séquentiel SPMF</SelectItem>
									</SelectContent>
								</Select>

								<p className="text-xs text-slate-200/50">
									Vous pourrez modifier ce choix plus tard si nécessaire.
								</p>
							</motion.div>
						)}

						{/* Étape 1 : séparateur */}
						{step === 1 && (
							<motion.div
								key="step-1"
								variants={STEP_VARIANTS}
								initial="initial"
								animate="animate"
								exit="exit"
								transition={{ duration: 0.2 }}
								className="space-y-3"
							>
								<h2 className="font-medium text-slate-50">
									Étape 2 : Détection du séparateur
								</h2>
								<p className="text-sm text-slate-200/60">
									Nous avons détecté le séparateur{" "}
									<strong>{detectedSeparator}</strong>. Vérifiez qu&apos;il est
									correct ou remplacez-le.
								</p>

								<div className="flex gap-2 items-center">
									<label className="text-sm">Séparateur :</label>
                                    <Select onValueChange={handleSeparatorChange} defaultValue={separator}>
                                        <SelectTrigger className="bg-[#303034] border border-slate-100/10">
                                            <SelectValue placeholder="Sélectionnez" />
                                        </SelectTrigger>
                                        <SelectContent className="bg-[#303034] border border-slate-100/10">
                                            <SelectItem value="," className="hover:bg-slate-100/10">, (virgule)</SelectItem>
                                            <SelectItem value=";" className="hover:bg-slate-100/10">; (point-virgule)</SelectItem>
                                            <SelectItem value="\t" className="hover:bg-slate-100/10">\t (tabulation)</SelectItem>
                                            <SelectItem value="|" className="hover:bg-slate-100/10">| (pipe)</SelectItem>
                                        </SelectContent>
                                    </Select>
								</div>

								{firstLine && (
									<div className="text-xs text-slate-200/40">
										Aperçu de la première ligne :{renderFirstLine()}
									</div>
								)}
							</motion.div>
						)}

						{/* Étape 2 : header ? */}
						{step === 2 && (
							<motion.div
								key="step-2"
								variants={STEP_VARIANTS}
								initial="initial"
								animate="animate"
								exit="exit"
								transition={{ duration: 0.2 }}
								className="space-y-3"
							>
								<h2 className="font-medium text-slate-50">
									Étape 3 : Ligne d&apos;en-tête
								</h2>
								<p className="text-sm text-slate-200/60">
									Le fichier {detectedHeaderLine ? "semble" : "ne semble pas"}{" "}
									contenir une ligne d&apos;en-tête. Confirmez.
								</p>

								<div className="flex gap-3 items-center">
									<button
										onClick={() => {
											setHasHeader(true);
											setWantsToCreateHeader(false);
											if (rawColumns.length > 0) setColumns(rawColumns);
										}}
										className={`px-3 py-1 rounded text-sm ${
											hasHeader
												? "bg-slate-100 text-black"
												: "bg-slate-100/5 text-slate-100/70"
										}`}
									>
										Oui, il y a un header
									</button>
									<button
										onClick={() => {
											setHasHeader(false);
											setWantsToCreateHeader(true);
											if (rawColumns.length > 0) {
												setColumns(
													rawColumns.map(
														(_, idx) => `col ${String.fromCharCode(65 + idx)}`
													)
												);
											}
										}}
										className={`px-3 py-1 rounded text-sm ${
											!hasHeader
												? "bg-slate-100 text-black"
												: "bg-slate-100/5 text-slate-100/70"
										}`}
									>
										Non, pas de header
									</button>
								</div>

								{firstLine && (
									<div className="mt-2">
										<p className="text-xs text-slate-200/40 mb-1">
											Première ligne détectée :
										</p>
										{renderFirstLine()}
									</div>
								)}

								{!hasHeader && (
									<p className="text-xs text-slate-200/40">
										On va créer les noms de colonnes à l&apos;étape suivante.
									</p>
								)}
							</motion.div>
						)}

						{/* Étape 3 : config colonnes */}
						{step === 3 && (
							<motion.div
								key="step-3"
								variants={STEP_VARIANTS}
								initial="initial"
								animate="animate"
								exit="exit"
								transition={{ duration: 0.2 }}
								className="space-y-3"
							>
								<h2 className="font-medium text-slate-50">
									Étape 4 : Configurer les colonnes
								</h2>
								<p className="text-sm text-slate-200/60">
									{hasHeader
										? "Modifiez les noms de colonnes si besoin."
										: "Vous avez indiqué qu’il n’y avait pas de header. Donnez un nom à chaque colonne."}
								</p>

								<div className="flex flex-wrap gap-3">
									{columns.map((col, idx) => (
										<div key={idx} className="flex flex-col gap-1">
											<label className="text-xs text-slate-200/60">
												Colonne {idx + 1}
											</label>
											<input
												className="bg-[#303034] border border-slate-100/10 rounded px-2 py-1 text-xs w-36"
												value={col}
												onChange={(e) =>
													handleChangeColumnName(idx, e.target.value)
												}
											/>
											{firstLine && (
												<p className="text-[10px] text-slate-200/40 truncate max-w-36">
													valeur ligne 1 :{" "}
													{(hasHeader
														? firstFiveLines?.[1] || firstLine
														: firstLine
													).split(separator)[idx] ?? ""}
												</p>
											)}
										</div>
									))}
								</div>
							</motion.div>
						)}

						{/* Étape 4 : colonnes utiles */}
						{step === 4 && (
							<motion.div
								key="step-4"
								variants={STEP_VARIANTS}
								initial="initial"
								animate="animate"
								exit="exit"
								transition={{ duration: 0.2 }}
								className="space-y-3"
							>
								<h2 className="font-medium text-slate-50">
									Étape 5 : Sélectionner les colonnes utiles
								</h2>
								<p className="text-sm text-slate-200/60">
									Sélectionnez uniquement les colonnes que vous souhaitez
									utiliser dans l&apos;analyse.
								</p>

								<div className="max-h-40 overflow-auto space-y-2 pr-2">
									{columns.map((col, idx) => (
										<label
											key={idx}
											className="flex items-center gap-2 text-sm cursor-pointer"
										>
											<Checkbox
												checked={usefulColumns.includes(idx)}
												onCheckedChange={(checked) =>
													handleToggleUseful(idx, checked)
												}
											/>
											<span className="truncate">
												{col || `Colonne ${idx + 1}`}
											</span>
										</label>
									))}
								</div>

								<div className="flex gap-2 pt-1">
									<Button
										type="button"
										variant="outline"
										className="bg-slate-100/10 hover:bg-slate-100/20"
										onClick={() =>
											setUsefulColumns(columns.map((_, index) => index))
										}
									>
										Tout cocher
									</Button>
									<Button
										type="button"
										variant="outline"
										className="bg-slate-100/10 hover:bg-slate-100/20"
										onClick={() => setUsefulColumns([])}
									>
										Tout décocher
									</Button>
								</div>
							</motion.div>
						)}
					</AnimatePresence>
				</div>

				{/* footer actions */}
				<div className="flex justify-between pt-4">
					<Button
						onClick={goPrev}
						disabled={step === 0}
						className="text-slate-100/70 hover:bg-slate-100/10 bg-transparent"
					>
						Précédent
					</Button>

					{step < 4 && fileType !== "spmf" ? (
						<Button
							onClick={goNext}
							className="bg-slate-100 text-black hover:bg-slate-100/80"
						>
							Suivant
						</Button>
					) : (
						<Button
							onClick={handleFinish}
							className="bg-slate-100 hover:bg-slate-100/80 text-black"
							disabled={editHeader.isPending}
						>
							{editHeader.isPending ? "Enregistrement..." : "Terminer"}
						</Button>
					)}
				</div>
			</DialogContent>
		</Dialog>
	);
};
