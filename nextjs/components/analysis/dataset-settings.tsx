"use client";

import {
	Popover,
	PopoverContent,
	PopoverTrigger,
} from "@/components/ui/popover";
import { Button } from "../ui/button";
import { Checkbox } from "../ui/checkbox";
import { Input, NumberInput } from "../ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import {
	Tooltip,
	TooltipContent,
	TooltipTrigger,
} from "@/components/ui/tooltip";
import type { DatasetHeader, PreprocessingSettings } from "@/app/types/dataset";
import { useState, useMemo } from "react";
import { Settings } from "lucide-react";
import { useEditDatasetHeader } from "@/hooks/use-edit-dataset-header";
import clsx from "clsx";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../ui/select";

interface DatasetSettingsProps {
	header: DatasetHeader;
	open: boolean;
	setOpen: (open: boolean) => void;
	settingsTab: string;
	setSettingsTab: (tab: string) => void;
}

const DatasetSettings = ({
	header,
	open,
	setOpen,
	settingsTab,
	setSettingsTab,
}: DatasetSettingsProps) => {
	const editDatasetHeader = useEditDatasetHeader();

	// ---- sources ----
	const cols = useMemo(
		() => (Array.isArray(header.columns) ? (header.columns as string[]) : []),
		[header.columns]
	);
	const initialUseful = useMemo(
		() =>
			Array.isArray(header.usefulColumns)
				? (header.usefulColumns as number[])
				: [],
		[header.usefulColumns]
	);

	const [datasetType, setDatasetType] = useState(header.data_type);
	const [fileType, setFileType] = useState(header.file_type);

	const handleFileTypeChange = (value: string) => {
		const dt = value.split("|")[0]
		const ft = value.split("|")[1]
		setDatasetType(dt as "transactionnel" | "sequentiel");
		setFileType(ft as "csv" | "spmf");
		editDatasetHeader.mutate({
			...header,
			data_type: dt,
			file_type: ft,
		});
	};

	// ---- state: Colonnes (rename) ----
	const [renameCols, setRenameCols] = useState<string[]>(
		cols.length ? cols : cols // no-op but keeps type clear
	);

	// ---- state: Colonnes utiles ----
	const [visibleCols, setVisibleCols] = useState<number[]>(initialUseful);

	// ---- state: Preprocessing (mock) ----
	const [pp, setPp] = useState({
		min_length: header.min_length,
		remove_duplicates: header.remove_duplicates,
		remove_missing: header.remove_missing,
		normalize_names: header.normalize_names,
		group_by_columns: header.group_by_columns,
		item_column: header.item_column,
		order_by_column: header.order_by_column,
		max_sequence_length: header.max_sequence_length,
	});

	// ----------------- Actions: Colonnes (rename) -----------------
	const onRenameChange = (idx: number, value: string) => {
		setRenameCols((prev) => {
			const next = [...prev];
			next[idx] = value;
			return next;
		});
	};

	const saveRenames = () => {
		// appelle le hook d’édition: columns: string[]
		editDatasetHeader.mutate({
			...header,
			columns: renameCols,
		});
	};

	// ----------------- Actions: Colonnes utiles -----------------
	const toggleUseful = (idx: number, checked: boolean | "indeterminate") => {
		setVisibleCols((prev) => {
			const exists = prev.includes(idx);
			const next = checked
				? exists
					? prev
					: [...prev, idx]
				: prev.filter((c) => c !== idx);
			// push vers l'API
			editDatasetHeader.mutate({
				...header,
				usefulColumns: next,
			});
			return next;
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
		const all = cols.map((_, i) => i);
		setVisibleCols(all);
		editDatasetHeader.mutate({
			...header,
			usefulColumns: all,
		});
	};

	const invertSelection = () => {
		const all = cols.map((_, i) => i);
		const inverted = all.filter((i) => !visibleCols.includes(i));
		setVisibleCols(inverted);
		editDatasetHeader.mutate({
			...header,
			usefulColumns: inverted,
		});
	};

	// UI helpers
	const badge = (label: string) => (
		<span className="inline-flex items-center rounded-md bg-slate-100/10 px-2.5 py-1 text-[11px] font-medium text-slate-300 border border-slate-100/5">
			{label}
		</span>
	);

	const onPPSave = (pp: PreprocessingSettings) => {
		const truePP: PreprocessingSettings = {
			...pp,
			min_length: pp.min_length < 1 ? 1 : pp.min_length,
			max_sequence_length:
				pp.max_sequence_length < pp.min_length
					? pp.min_length
					: pp.max_sequence_length,
		};
		setPp(truePP);
		editDatasetHeader.mutate({
			...header,
			...truePP,
		});
	};

	return (
		<Popover open={open} onOpenChange={setOpen}>
			<Tooltip>
				<TooltipTrigger asChild>
					<PopoverTrigger asChild>
						<Button
							className="bg-slate-100/10 hover:bg-slate-100/20 transition-all duration-200 cursor-pointer border border-slate-100/5"
							onClick={(e) => e.stopPropagation()}
						>
							<Settings className="w-4 h-4" />
						</Button>
					</PopoverTrigger>
				</TooltipTrigger>
				<TooltipContent>
					Paramètres du dataset
				</TooltipContent>
			</Tooltip>

			<PopoverContent
				className="w-[760px] bg-[#303034] backdrop-blur-xl border border-slate-100/10 shadow-2xl p-0 rounded-xl"
				align="end"
				onClick={(e) => e.stopPropagation()}
			>
				<Tabs
					defaultValue="columns"
					value={settingsTab}
					onValueChange={setSettingsTab}
					className="w-full"
				>
					{/* Header avec tabs et badges */}
					<div className="flex items-center justify-between px-6 pt-5 pb-4 border-b border-slate-100/5">
					<div className="flex items-center gap-2">
						<TabsList className="bg-slate-100/5 p-1 rounded-lg">
							<TabsTrigger 
								value="dataset"
								className="data-[state=active]:bg-slate-100/10 data-[state=active]:text-slate-100 text-slate-400 transition-all duration-200"
							>
								Dataset
							</TabsTrigger>
						</TabsList>
						{header.file_type != "spmf" && (
						<TabsList className="bg-slate-100/5 p-1 rounded-lg">
							<TabsTrigger 
								value="columns"
								className="data-[state=active]:bg-slate-100/10 data-[state=active]:text-slate-100 text-slate-400 transition-all duration-200"
							>
								Colonnes
							</TabsTrigger>
							<TabsTrigger 
								value="useful"
								className="data-[state=active]:bg-slate-100/10 data-[state=active]:text-slate-100 text-slate-400 transition-all duration-200"
							>
								Colonnes utiles
							</TabsTrigger>
							
							<TabsTrigger 
								value="preprocessing"
								className="data-[state=active]:bg-slate-100/10 data-[state=active]:text-slate-100 text-slate-400 transition-all duration-200"
							>
								Preprocessing
							</TabsTrigger>
							
						</TabsList>)}
						</div>
						<div className="flex gap-2">
							{badge(header.extension)} {badge(`${cols.length} cols`)}
						</div>
					</div>

					<TabsContent value="dataset" className="px-6 pb-5 pt-4 m-0">
						<div className="text-sm text-slate-100 font-medium mb-4">
							Selectioner le type de dataset
						</div>
						<Select onValueChange={handleFileTypeChange} defaultValue={header.data_type + "|" + header.file_type}>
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
					</TabsContent>

					{/* ---- Colonnes: rename ---- */}
					<TabsContent value="columns" className="px-6 pb-5 pt-4 m-0">
						<div className="text-sm text-slate-100/90 mb-4 flex items-center gap-2">
							<span>Renommer les colonnes</span>
							<span className="text-slate-100/70 text-xs">
								(appuie sur <kbd className="px-1.5 py-0.5 bg-slate-100/10 rounded text-[10px] border border-slate-100/10">Entrée</kbd> ou clique sur "Enregistrer")
							</span>
						</div>
						<ScrollArea className="h-72 pr-3">
							<div className="grid grid-cols-2 gap-3">
								{cols.map((col, idx) => (
									<div key={idx} className="flex items-center gap-3 group">
										<span className="w-14 shrink-0 text-xs text-slate-100/50 font-medium group-hover:text-slate-400 transition-colors">
											Col {idx + 1}
										</span>
										<Input
											value={renameCols[idx] ?? ""}
											onChange={(e) => onRenameChange(idx, e.target.value)}
											onKeyDown={(e) => {
												if (e.key === "Enter") saveRenames();
											}}
											className="bg-slate-100/5 border-slate-100/10 text-slate-100 focus:border-slate-100/20 focus:bg-slate-100/10 transition-all duration-200 placeholder:text-slate-600"
											placeholder={`Colonne ${idx + 1}`}
										/>
									</div>
								))}
							</div>
						</ScrollArea>
						<div className="flex justify-end gap-3 pt-4 mt-2 border-t border-slate-100/5">
							<Button
								variant="ghost"
								className="bg-slate-100/5 hover:bg-slate-100/10 text-slate-300 transition-all duration-200 border border-slate-100/5"
								onClick={() => setRenameCols(cols)}
							>
								Réinitialiser
							</Button>
							<Button
								className="bg-slate-100 text-slate-900 hover:bg-slate-200 transition-all duration-200 shadow-lg shadow-slate-100/10"
								onClick={saveRenames}
							>
								Enregistrer
							</Button>
						</div>
					</TabsContent>

					{/* ---- Colonnes utiles: redesign ---- */}
					<TabsContent value="useful" className="px-6 pb-5 pt-4 m-0">
						<div className="flex items-center justify-between mb-4">
							<div className="text-sm text-slate-100 font-medium">
								Choisis les colonnes à afficher
							</div>
							<div className="flex gap-2">
								<Button
									size="sm"
									variant="ghost"
									className="bg-slate-100/5 hover:bg-slate-100/10 text-slate-100 text-xs transition-all duration-200 border border-slate-100/5"
									onClick={selectAll}
								>
									Tout cocher
								</Button>
								<Button
									size="sm"
									variant="ghost"
									className="bg-slate-100/5 hover:bg-slate-100/10 text-slate-100 text-xs transition-all duration-200 border border-slate-100/5"
									onClick={unSelectAll}
								>
									Tout décocher
								</Button>
								<Button
									size="sm"
									variant="ghost"
									className="bg-slate-100/5 hover:bg-slate-100/10 text-slate-100 text-xs transition-all duration-200 border border-slate-100/5"
									onClick={invertSelection}
								>
									Inverser
								</Button>
							</div>
						</div>

						<ScrollArea className="h-72 pr-3">
							<div className="grid grid-cols-2 md:grid-cols-3 gap-2">
								{cols.map((col, idx) => (
									<label
										key={idx}
										className={clsx(
											"flex items-center gap-2.5 rounded-lg px-3 py-2.5 cursor-pointer transition-all duration-200 border",
											visibleCols.includes(idx)
												? "bg-slate-100/10 border-slate-100/20 shadow-sm"
												: "bg-slate-100/5 border-slate-100/5 hover:bg-slate-100/10 hover:border-slate-100/15"
										)}
									>
										<Checkbox
											checked={visibleCols.includes(idx)}
											onCheckedChange={(checked) => toggleUseful(idx, checked)}
											className="data-[state=checked]:bg-slate-100 data-[state=checked]:border-slate-100"
										/>
										<span className={clsx(
											"truncate text-sm transition-colors",
											visibleCols.includes(idx) ? "text-slate-100" : "text-slate-400"
										)}>
											{col || `Colonne ${idx + 1}`}
										</span>
									</label>
								))}
							</div>
						</ScrollArea>
					</TabsContent>

					{header.file_type != "spmf" && <TabsContent value="preprocessing" className="px-6 pb-5 pt-4 m-0">
						<ScrollArea className="h-72 pr-3">
							{/* Section: Options de nettoyage */}
							<div className="space-y-4">
								<div className="text-xs font-semibold text-slate-100/60 uppercase tracking-wider mb-3">
									Options de nettoyage
								</div>
								<div className="bg-slate-100/5 rounded-lg p-4 border border-slate-100/5">
									<div className="grid grid-cols-2 gap-4">
										{/* Longueur minimale */}
										<label className="flex items-center justify-between gap-3 group">
											<span className="text-sm text-slate-100 group-hover:text-slate-100 transition-colors">
												Longueur minimale
											</span>
											<NumberInput
												value={pp.min_length}
												onChange={(v) => setPp((p) => ({ ...p, min_length: v }))}
												onBlur={() => {
													onPPSave({
														...pp,
														min_length: pp.min_length < 1 ? 1 : pp.min_length,
													});
												}}
												className="w-20 bg-slate-100/5 border-slate-100/10 text-slate-100 focus:border-slate-100/20 focus:bg-slate-100/10 transition-all duration-200 text-center"
											/>
										</label>

										{/* Supprimer doublons */}
										<label className="flex items-center justify-between gap-3 group cursor-pointer">
											<span className="text-sm text-slate-100 group-hover:text-slate-100 transition-colors">
												Supprimer doublons
											</span>
											<Checkbox
												checked={pp.remove_duplicates}
												onCheckedChange={(c) =>
													onPPSave({ ...pp, remove_duplicates: !!c })
												}
												className="data-[state=checked]:bg-slate-100 data-[state=checked]:border-slate-100"
											/>
										</label>

										{/* Longueur max séquence */}
										<label className="flex items-center justify-between gap-3 group">
											<span className="text-sm text-slate-100 group-hover:text-slate-100 transition-colors">
												Longueur max séquence
											</span>
											<NumberInput
												value={pp.max_sequence_length}
												onChange={(v) =>
													setPp((p) => ({ ...p, max_sequence_length: v }))
												}
												onBlur={() => {
													onPPSave({
														...pp,
														max_sequence_length:
															pp.max_sequence_length < pp.min_length
																? pp.min_length
																: pp.max_sequence_length,
													});
												}}
												className="w-20 bg-slate-100/5 border-slate-100/10 text-slate-100 focus:border-slate-100/20 focus:bg-slate-100/10 transition-all duration-200 text-center"
											/>
										</label>

										{/* Supprimer manquants */}
										<label className="flex items-center justify-between gap-3 group cursor-pointer">
											<span className="text-sm text-slate-100 group-hover:text-slate-100 transition-colors">
												Supprimer manquants
											</span>
											<Checkbox
												checked={pp.remove_missing}
												onCheckedChange={(c) =>
													onPPSave({ ...pp, remove_missing: !!c })
												}
												className="data-[state=checked]:bg-slate-100 data-[state=checked]:border-slate-100"
											/>
										</label>

										{/* Normaliser noms */}
										<label className="flex items-center justify-between gap-3 group cursor-pointer">
											<span className="text-sm text-slate-100 group-hover:text-slate-100 transition-colors">
												Normaliser noms
											</span>
											<Checkbox
												checked={pp.normalize_names}
												onCheckedChange={(c) =>
													onPPSave({ ...pp, normalize_names: !!c })
												}
												className="data-[state=checked]:bg-slate-100 data-[state=checked]:border-slate-100"
											/>
										</label>
									</div>
								</div>
							</div>

							{/* Section: Options d'aggregation */}
							<div className="space-y-4 mt-6">
								<div className="text-xs font-semibold text-slate-100/60 uppercase tracking-wider mb-3">
									Options d'aggregation
								</div>
								<div className="bg-slate-100/5 rounded-lg p-4 border border-slate-100/5">
									<div className="grid grid-cols-2 gap-4">
										{/* Group By */}
										<label className="flex items-center justify-between gap-3 group">
											<span className="text-sm text-slate-100 group-hover:text-slate-100 transition-colors">
												Group By
											</span>
											<Select
												onValueChange={(e) =>
													onPPSave({ ...pp, group_by_columns: e })
												}
											>
												<SelectTrigger className="w-48 bg-slate-100/5 border-slate-100/10 hover:bg-slate-100/10 transition-all duration-200">
													{pp.group_by_columns === "none"
														? "—"
														: pp.group_by_columns}
												</SelectTrigger>
												<SelectContent className="bg-slate-800 border-slate-700">
													{header.columns?.map((c, i) => {
														if (
															header.usefulColumns.includes(i) &&
															c !== pp.group_by_columns
														) {
															return (
																<SelectItem key={`o-${i}`} value={c} className="hover:bg-slate-700">
																	{c}
																</SelectItem>
															);
														}
													})}
												</SelectContent>
											</Select>
										</label>

										{/* Order By */}
										{header.data_type === "sequentiel" && (
											<label className="flex items-center justify-between gap-3 group">
												<span className="text-sm text-slate-300 group-hover:text-slate-100 transition-colors">
													Order By
												</span>
												<Select
													onValueChange={(e) =>
														onPPSave({ ...pp, order_by_column: e })
													}
												>
													<SelectTrigger className="w-48 bg-slate-100/5 border-slate-100/10 hover:bg-slate-100/10 transition-all duration-200">
														{pp.order_by_column === "none"
															? "—"
															: pp.order_by_column}
													</SelectTrigger>
													<SelectContent className="bg-slate-800 border-slate-700">
														{header.columns?.map((c, i) => {
															if (
																header.usefulColumns.includes(i) &&
																c !== pp.order_by_column
															) {
																return (
																	<SelectItem key={`o-${i}`} value={c} className="hover:bg-slate-700">
																		{c}
																	</SelectItem>
																);
															}
														})}
													</SelectContent>
												</Select>
											</label>
										)}
									</div>
								</div>
							</div>
						</ScrollArea>
					</TabsContent>}
				</Tabs>
			</PopoverContent>
		</Popover>
	);
};

export default DatasetSettings;
