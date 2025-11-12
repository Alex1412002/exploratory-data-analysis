"use client";

import {
	Popover,
	PopoverContent,
	PopoverTrigger,
} from "@/components/ui/popover";
import { Button } from "../ui/button";
import { Checkbox } from "../ui/checkbox";
import { Input } from "../ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import {
	Tooltip,
	TooltipContent,
	TooltipTrigger,
} from "@/components/ui/tooltip";
import type { DatasetHeader } from "@/app/types/dataset";
import { useState, useMemo } from "react";
import { Settings } from "lucide-react";
import { useEditDatasetHeader } from "@/hooks/use-edit-dataset-header";
import clsx from "clsx";

interface DatasetSettingsProps {
	header: DatasetHeader;
}

const DatasetSettings = ({ header }: DatasetSettingsProps) => {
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
		min_length: 1,
		remove_duplicates: true,
		remove_missing: true,
		normalize_names: true,
		group_by_columns: [] as string[],
		item_column: "" as string,
		timestamp_column: "" as string | null,
		binarize: false,
		numerical_columns: [] as string[],
		max_sequence_length: "" as number | "" | null,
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

	// ----------------- Actions: Preprocessing (mock) -----------------
	const savePreprocessing = () => {
		// MOCK : ici tu appelleras ton endpoint plus tard
		// par ex: prettyFetch("/api/preprocessing", { method: "POST", body: {...pp, datasetId: header.id } })
		// Pour l’instant on log seulement:
		// eslint-disable-next-line no-console
		console.log("Preprocessing settings (mock):", {
			...pp,
			datasetId: header.id,
		});
	};

	const numericGuess = useMemo(() => {
		// devine les colonnes numériques: simple heuristique (si nom contient 'id' ou 'amount' etc.)
		const guessers = [
			/id$/i,
			/score/i,
			/amount/i,
			/price/i,
			/qty|quantity/i,
			/age/i,
		];
		return cols.filter((c) => guessers.some((r) => r.test(c ?? "")));
	}, [cols]);

	// UI helpers
	const badge = (label: string) => (
		<span className="inline-flex items-center rounded-md bg-slate-100/10 px-2 py-0.5 text-[10px] font-medium text-slate-200">
			{label}
		</span>
	);

	return (
		<Popover>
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
				className="w-[720px] bg-[#303034] border border-slate-100/10 mr-4 p-0"
				align="end"
				onClick={(e) => e.stopPropagation()}
			>
				<Tabs defaultValue="columns" className="w-full">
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

					{/* ---- Preprocessing: mock ---- */}
					<TabsContent value="preprocessing" className="px-3 pb-3">
						<ScrollArea className="h-64 pr-3">
							<div className="grid grid-cols-2 gap-3">
								{/* Lignes 1: switches / inputs simples */}
								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">Longueur minimale</span>
									<Input
										type="number"
										min={1}
										value={pp.min_length}
										onChange={(e) =>
											setPp((p) => ({
												...p,
												min_length: Math.max(1, Number(e.target.value || 1)),
											}))
										}
										className="w-24 bg-black/20 border-slate-100/10 text-slate-100"
									/>
								</label>

								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">
										Supprimer doublons
									</span>
									<Checkbox
										checked={pp.remove_duplicates}
										onCheckedChange={(c) =>
											setPp((p) => ({ ...p, remove_duplicates: !!c }))
										}
									/>
								</label>

								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">
										Supprimer manquants
									</span>
									<Checkbox
										checked={pp.remove_missing}
										onCheckedChange={(c) =>
											setPp((p) => ({ ...p, remove_missing: !!c }))
										}
									/>
								</label>

								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">
										Normaliser noms
									</span>
									<Checkbox
										checked={pp.normalize_names}
										onCheckedChange={(c) =>
											setPp((p) => ({ ...p, normalize_names: !!c }))
										}
									/>
								</label>

								<label className="flex items-center justify-between gap-2">
									<span className="text-sm">Longueur max séquence</span>
									<Input
										type="number"
										min={1}
										value={pp.max_sequence_length ?? ""}
										onChange={(e) =>
											setPp((p) => ({
												...p,
												max_sequence_length: e.target.value
													? Number(e.target.value)
													: null,
											}))
										}
										className="w-24 bg-black/20 border-slate-100/10 text-slate-100"
									/>
								</label>
							</div>

							{/* Sélections par colonnes (mock multi-sélection via checkboxes simples) */}
							<div className="mt-4 space-y-3">
								<div>
									<div className="text-xs text-slate-400 mb-1">
										Colonnes de regroupement
									</div>
									<div className="grid grid-cols-2 md:grid-cols-3 gap-2">
										{cols.map((c, i) => (
											<label key={`g-${i}`} className="flex items-center gap-2">
												<Checkbox
													checked={pp.group_by_columns.includes(c)}
													onCheckedChange={(checked) =>
														setPp((p) => ({
															...p,
															group_by_columns: checked
																? Array.from(
																		new Set([...p.group_by_columns, c])
																  )
																: p.group_by_columns.filter((x) => x !== c),
														}))
													}
												/>
												<span className="text-sm truncate">
													{c || `Col ${i + 1}`}
												</span>
											</label>
										))}
									</div>
								</div>

								<div className="grid grid-cols-2 gap-3">
									<label className="flex items-center justify-between gap-2">
										<span className="text-sm">Colonne items (item_column)</span>
										<select
											className="w-48 rounded-md bg-black/20 border border-slate-100/10 px-2 py-1 text-slate-100"
											value={pp.item_column}
											onChange={(e) =>
												setPp((p) => ({ ...p, item_column: e.target.value }))
											}
										>
											<option value="">—</option>
											{cols.map((c, i) => (
												<option key={`i-${i}`} value={c}>
													{c || `Col ${i + 1}`}
												</option>
											))}
										</select>
									</label>

									<label className="flex items-center justify-between gap-2">
										<span className="text-sm">
											Colonne temporelle
										</span>
										<select
											className="w-48 rounded-md bg-black/20 border border-slate-100/10 px-2 py-1 text-slate-100"
											value={pp.timestamp_column ?? ""}
											onChange={(e) =>
												setPp((p) => ({
													...p,
													timestamp_column: e.target.value || null,
												}))
											}
										>
											<option value="">—</option>
											{cols.map((c, i) => (
												<option key={`t-${i}`} value={c}>
													{c || `Col ${i + 1}`}
												</option>
											))}
										</select>
									</label>
								</div>
							</div>
						</ScrollArea>

						<div className="flex justify-end gap-2 pt-3">
							<Button
								variant="ghost"
								className="bg-slate-100/10 hover:bg-slate-100/20"
								onClick={() =>
									setPp({
										min_length: 1,
										remove_duplicates: true,
										remove_missing: true,
										normalize_names: true,
										group_by_columns: [],
										item_column: "",
										timestamp_column: null,
										binarize: false,
										numerical_columns: [],
										max_sequence_length: null,
									})
								}
							>
								Réinitialiser
							</Button>
							<Button
								className="bg-slate-200 text-slate-900 hover:bg-slate-300"
								onClick={savePreprocessing}
							>
								Enregistrer
							</Button>
						</div>
					</TabsContent>
				</Tabs>
			</PopoverContent>
		</Popover>
	);
};

export default DatasetSettings;
