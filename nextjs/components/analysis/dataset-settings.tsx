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
import { Select, SelectContent, SelectItem, SelectTrigger } from "../ui/select";
import { on } from "events";
import { ppid } from "process";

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
		<span className="inline-flex items-center rounded-md bg-slate-100/10 px-2 py-0.5 text-[10px] font-medium text-slate-200">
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
							className="bg-slate-100/10 hover:bg-slate-100/20 cursor-pointer"
							onClick={(e) => e.stopPropagation()}
						>
							<Settings />
						</Button>
					</PopoverTrigger>
				</TooltipTrigger>
				<TooltipContent>Paramètres du dataset</TooltipContent>
			</Tooltip>

			<PopoverContent
				className="w-[720px] bg-[#303034] border border-slate-100/10 p-0"
				align="end"
				onClick={(e) => e.stopPropagation()}
			>
				<Tabs
					defaultValue="columns"
					value={settingsTab}
					onValueChange={setSettingsTab}
					className="w-full"
				>
					<div className="flex items-center justify-between px-3 pt-3 pb-4">
						<TabsList className="bg-transparent">
							<TabsTrigger value="columns">Colonnes</TabsTrigger>
							<TabsTrigger value="useful">Colonnes utiles</TabsTrigger>
							<TabsTrigger value="preprocessing">Preprocessing</TabsTrigger>
						</TabsList>
						<div className="pr-3">
							{badge(header.extension)} {badge(`${cols.length} cols`)}
						</div>
					</div>

					{/* ---- Colonnes: rename ---- */}
					<TabsContent value="columns" className="px-3 pb-3">
						<div className="text-sm text-slate-200 mb-2">
							Renommer les colonnes (appuie sur <kbd>Entrée</kbd> ou clique sur
							“Enregistrer”)
						</div>
						<ScrollArea className="h-64 pr-3">
							<div className="grid grid-cols-2 gap-3">
								{cols.map((col, idx) => (
									<div key={idx} className="flex items-center gap-2">
										<span className="w-14 shrink-0 text-xs text-slate-400">
											Col {idx + 1}
										</span>
										<Input
											value={renameCols[idx] ?? ""}
											onChange={(e) => onRenameChange(idx, e.target.value)}
											onKeyDown={(e) => {
												if (e.key === "Enter") saveRenames();
											}}
											className="bg-black/20 border-slate-100/10 text-slate-100"
											placeholder={`Colonne ${idx + 1}`}
										/>
									</div>
								))}
							</div>
						</ScrollArea>
						<div className="flex justify-end gap-2 pt-3">
							<Button
								variant="ghost"
								className="bg-slate-100/10 hover:bg-slate-100/20"
								onClick={() => setRenameCols(cols)}
							>
								Réinitialiser
							</Button>
							<Button
								className="bg-slate-200 text-slate-900 hover:bg-slate-300"
								onClick={saveRenames}
							>
								Enregistrer
							</Button>
						</div>
					</TabsContent>

					{/* ---- Colonnes utiles: redesign ---- */}
					<TabsContent value="useful" className="px-3 pb-3">
						<div className="flex items-center justify-between mb-2">
							<div className="text-sm text-slate-200">
								Choisis les colonnes à afficher
							</div>
							<div className="flex gap-2">
								<Button
									size="sm"
									variant="ghost"
									className="bg-slate-100/10 hover:bg-slate-100/20"
									onClick={selectAll}
								>
									Tout cocher
								</Button>
								<Button
									size="sm"
									variant="ghost"
									className="bg-slate-100/10 hover:bg-slate-100/20"
									onClick={unSelectAll}
								>
									Tout décocher
								</Button>
								<Button
									size="sm"
									variant="ghost"
									className="bg-slate-100/10 hover:bg-slate-100/20"
									onClick={invertSelection}
								>
									Inverser
								</Button>
							</div>
						</div>

						<ScrollArea className="h-64 pr-3">
							<div className="grid grid-cols-2 md:grid-cols-3 gap-2">
								{cols.map((col, idx) => (
									<label
										key={idx}
										className={clsx(
											"flex items-center gap-2 rounded-md px-2 py-1",
											visibleCols.includes(idx)
												? "bg-slate-100/10"
												: "bg-transparent hover:bg-slate-100/5"
										)}
									>
										<Checkbox
											checked={visibleCols.includes(idx)}
											onCheckedChange={(checked) => toggleUseful(idx, checked)}
										/>
										<span className="truncate text-sm">
											{col || `Colonne ${idx + 1}`}
										</span>
									</label>
								))}
							</div>
						</ScrollArea>
					</TabsContent>

					<TabsContent value="preprocessing" className="px-3 pb-3">
						<ScrollArea className="h-64 pr-3">
							<div className="text-slate-100/50 mb-2">Options de nettoyage</div>
							<div className="grid grid-cols-2 gap-3 mx-4">
								{/* Lignes 1: switches / inputs simples */}
								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">Longueur minimale</span>
									<NumberInput
										value={pp.min_length}
										onChange={(v) => setPp((p) => ({ ...p, min_length: v }))}
										onBlur={() => {
											onPPSave({
												...pp,
												min_length: pp.min_length < 1 ? 1 : pp.min_length,
											});
										}}
										className="w-24 bg-black/20 border-slate-100/10 text-slate-100"
									/>
								</label>

								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">Supprimer doublons</span>
									<Checkbox
										checked={pp.remove_duplicates}
										onCheckedChange={(c) =>
											onPPSave({ ...pp, remove_duplicates: !!c })
										}
									/>
								</label>

								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">Longueur max séquence</span>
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
										className="w-24 bg-black/20 border-slate-100/10 text-slate-100"
									/>
								</label>

								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">Supprimer manquants</span>
									<Checkbox
										checked={pp.remove_missing}
										onCheckedChange={(c) =>
											onPPSave({ ...pp, remove_missing: !!c })
										}
									/>
								</label>

								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">Normaliser noms</span>
									<Checkbox
										checked={pp.normalize_names}
										onCheckedChange={(c) =>
											onPPSave({ ...pp, normalize_names: !!c })
										}
									/>
								</label>
							</div>

							{/* Sélections par colonnes (mock multi-sélection via checkboxes simples) */}
							<div className="mt-8 text-slate-100/50 mb-2">
								Options d'aggregation
							</div>
							<div className="grid grid-cols-2 gap-3 mx-4">
								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">Group By</span>
									<Select
										onValueChange={(e) =>
											onPPSave({ ...pp, group_by_columns: e })
										}
									>
										<SelectTrigger className="w-48">
											{pp.group_by_columns === "none"
												? "—"
												: pp.group_by_columns}
										</SelectTrigger>
										<SelectContent>
											{header.columns?.map((c, i) => {
												if (
													header.usefulColumns.includes(i) &&
													c !== pp.group_by_columns
												) {
													return (
														<SelectItem key={`o-${i}`} value={c}>
															{c}
														</SelectItem>
													);
												}
											})}
										</SelectContent>
									</Select>
								</label>

								{header.data_type === "sequentiel" && (
									<label className="flex items-center justify-between gap-2">
										<span className="text-sm">Order By</span>
										<Select
											onValueChange={(e) =>
												onPPSave({ ...pp, order_by_column: e })
											}
										>
											<SelectTrigger className="w-48">
												{pp.order_by_column === "none"
													? "—"
													: pp.order_by_column}
											</SelectTrigger>
											<SelectContent>
												{header.columns?.map((c, i) => {
													if (
														header.usefulColumns.includes(i) &&
														c !== pp.order_by_column
													) {
														return (
															<SelectItem key={`o-${i}`} value={c}>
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
						</ScrollArea>
					</TabsContent>
				</Tabs>
			</PopoverContent>
		</Popover>
	);
};

export default DatasetSettings;
