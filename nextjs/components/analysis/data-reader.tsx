"use client";

import { DatasetHeader } from "@/app/types/dataset";
import { useState, useMemo } from "react";

type CSVReaderProps = {
	content: string;
	datasetHeader: DatasetHeader;
};

const DataViewer = ({ content, datasetHeader }: CSVReaderProps) => {
	if (datasetHeader.file_type === "csv") {
		return <CSVReader content={content} datasetHeader={datasetHeader} />;
	}
	if (datasetHeader.file_type === "spmf") {
		return <SPMFReader content={content} datasetHeader={datasetHeader} />;
	}
};
export default DataViewer;

function SPMFReader({ content, datasetHeader }: CSVReaderProps) {
	const pageSize = 100;
	const [page, setPage] = useState(0);
	const rows = content.split(datasetHeader.data_type === "sequentiel" ? "-2" : "\n").filter((r) => r.trim().length > 0);
	const displayRows = useMemo(() => {
		const start = page * pageSize;
		const end = start + pageSize;
		return rows.slice(start, end);
	}, [page]);

	const goPrev = () => setPage((p) => Math.max(0, p - 1));
	const goNext = () => setPage((p) => Math.min(totalPages - 1, p + 1));
	const totalPages = Math.max(1, Math.ceil(rows.length / pageSize));

	const header = ["id", datasetHeader.data_type === "sequentiel" ? "sequences" : "transactions"]


	if (!content) {
		return <p className="text-sm text-muted-foreground">Fichier vide.</p>;
	};
	
	if (rows.length === 0) {
		return <p className="text-sm text-muted-foreground">Fichier vide.</p>;
	}

	return (
		<div className="space-y-2">
			<div className="w-full max-h-[70vh] overflow-auto border border-slate-100/10 rounded-lg">
				<table className="min-w-full text-sm border-collapse">
					<thead className="bg-slate-100/5 sticky top-0 z-10 backdrop-blur-sm">
						<tr>
							{header.map(
								(col, i) =>
										<th
											key={i}
											className="px-3 py-2 text-left font-semibold border-b border-muted/40 bg-background/60 backdrop-blur-sm whitespace-nowrap"
										>
											{col}
										</th>
							)}
						</tr>
					</thead>
					<tbody>
						{displayRows.map((line, rowIndex) => (
							<tr
								key={rowIndex}
								className={
									rowIndex % 2 === 0 ? "bg-slate-100/10" : "bg-slate-100/5"
								}
							>
								<td
									className="px-3 py-2 border-b border-slate-100/10 text-foreground/90 whitespace-nowrap overflow-hidden text-ellipsis max-w-[300px]"
								>
									{rowIndex + page * pageSize}
								</td>
								<td
									className="px-3 py-2 border-b border-slate-100/10 text-foreground/90 whitespace-nowrap overflow-hidden text-ellipsis max-w-[300px]"
								>
									{line}
								</td>
							</tr>
						))}
					</tbody>
				</table>
			</div>

			{/* Pagination */}
			<div className="flex items-center justify-between gap-4">
				<p className="text-xs text-muted-foreground">
					Page {page + 1} / {totalPages} • lignes{" "}
					{rows.length === 0
						? "0"
						: `${page * pageSize + 1}-${Math.min(
								(page + 1) * pageSize,
								rows.length
						  )}`}{" "}
					sur {rows.length}
				</p>
				<div className="flex gap-2">
					<button
						onClick={goPrev}
						disabled={page === 0}
						className="px-3 py-1 text-sm rounded border border-slate-100/10 hover:bg-slate-100/20 disabled:opacity-50 disabled:hover:bg-transparent"
					>
						Page précédente
					</button>
					<button
						onClick={goNext}
						disabled={page >= totalPages - 1}
						className="px-3 py-1 text-sm rounded border border-slate-100/10 hover:bg-slate-100/20 disabled:opacity-50 disabled:hover:bg-transparent"
					>
						Page Suivante
					</button>
				</div>
			</div>
		</div>
	);
}

function CSVReader({ content, datasetHeader }: CSVReaderProps) {
	if (!content) {
		return <p className="text-sm text-muted-foreground">Fichier vide.</p>;
	}

	const rows = content.split(/\r?\n/).filter((r) => r.trim().length > 0);
	if (rows.length === 0) {
		return <p className="text-sm text-muted-foreground">Fichier vide.</p>;
	}

	const separator = datasetHeader.separator!;
	const parsed = rows.map((row) => row.split(separator));

	const header = datasetHeader.columns!;
	const dataRows = datasetHeader.headerLine ? parsed.slice(1) : parsed;

	const pageSize = 100;
	const [page, setPage] = useState(0);
	const totalPages = Math.max(1, Math.ceil(dataRows.length / pageSize));

	const displayRows = useMemo(() => {
		const start = page * pageSize;
		const end = start + pageSize;
		return dataRows.slice(start, end);
	}, [dataRows, page]);

	const goPrev = () => setPage((p) => Math.max(0, p - 1));
	const goNext = () => setPage((p) => Math.min(totalPages - 1, p + 1));

	// fonction pour savoir si une colonne est visible
	const isColVisible = (index: number) => {
		if (!datasetHeader) return true;
		return datasetHeader.usefulColumns.includes(index);
	};

	return (
		<div className="space-y-2">
			<div className="w-full max-h-[70vh] overflow-auto border border-slate-100/10 rounded-lg">
				<table className="min-w-full text-sm border-collapse">
					<thead className="bg-slate-100/5 sticky top-0 z-10 backdrop-blur-sm">
						<tr>
							{header.map(
								(col, i) =>
									isColVisible(i) && (
										<th
											key={i}
											className="px-3 py-2 text-left font-semibold border-b border-muted/40 bg-background/60 backdrop-blur-sm whitespace-nowrap"
										>
											{col}
										</th>
									)
							)}
						</tr>
					</thead>
					<tbody>
						{displayRows.map((cols, rowIndex) => (
							<tr
								key={rowIndex}
								className={
									rowIndex % 2 === 0 ? "bg-slate-100/10" : "bg-slate-100/5"
								}
							>
								{cols.map(
									(col, colIndex) =>
										isColVisible(colIndex) && (
											<td
												key={colIndex}
												className="px-3 py-2 border-b border-slate-100/10 text-foreground/90 whitespace-nowrap overflow-hidden text-ellipsis max-w-[300px]"
											>
												{col}
											</td>
										)
								)}
							</tr>
						))}
					</tbody>
				</table>

				{dataRows.length === 0 && (
					<p className="p-2 text-xs text-muted-foreground">Aucune donnée.</p>
				)}
			</div>

			{/* Pagination */}
			<div className="flex items-center justify-between gap-4">
				<p className="text-xs text-muted-foreground">
					Page {page + 1} / {totalPages} • lignes{" "}
					{dataRows.length === 0
						? "0"
						: `${page * pageSize + 1}-${Math.min(
								(page + 1) * pageSize,
								dataRows.length
						  )}`}{" "}
					sur {dataRows.length}
				</p>
				<div className="flex gap-2">
					<button
						onClick={goPrev}
						disabled={page === 0}
						className="px-3 py-1 text-sm rounded border border-slate-100/10 hover:bg-slate-100/20 disabled:opacity-50 disabled:hover:bg-transparent"
					>
						Page précédente
					</button>
					<button
						onClick={goNext}
						disabled={page >= totalPages - 1}
						className="px-3 py-1 text-sm rounded border border-slate-100/10 hover:bg-slate-100/20 disabled:opacity-50 disabled:hover:bg-transparent"
					>
						Page Suivante
					</button>
				</div>
			</div>
		</div>
	);
}
