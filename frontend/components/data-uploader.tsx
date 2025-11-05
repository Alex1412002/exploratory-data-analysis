"use client";

import { useState, useRef } from "react";
import { Upload, File as FileIcon, AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import Goal from "./root/goal";
import { useAddDataset } from "@/hooks/use-add-dataset";
import { useRouter } from "next/navigation";
import { dbSet } from "@/lib/indexed-db";

export function DataUploader() {
	const [isDragging, setIsDragging] = useState(false);
	const [error, setError] = useState("");
	const [loading, setLoading] = useState(false);
	const [fileName, setFileName] = useState<string | null>(null);
	const [fileSize, setFileSize] = useState<number | null>(null);
	const [preview, setPreview] = useState<string | null>(null);
	const fileInputRef = useRef<HTMLInputElement>(null);
	const addDataset = useAddDataset();
	const router = useRouter();

	const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
		e.preventDefault();
		setIsDragging(true);
	};

	const handleDragLeave = (e: React.DragEvent<HTMLDivElement>) => {
		e.preventDefault();
		setIsDragging(false);
	};

	const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
		e.preventDefault();
		setIsDragging(false);
		const f = e.dataTransfer?.files?.[0] ?? null;
		processFile(f);
	};

	const processFile = async (file: File | null) => {
		if (!file) return;
		setError("");
		setLoading(true);

		try {
			const newDataset = await addDataset(file.name, formatBytes(file.size));
			if (!newDataset) {
				setError("Impossible d'ajouter le dataset.");
				setLoading(false);
				return;
			}

			const reader = new FileReader();
			reader.onload = async (e) => {
				const content = e.target?.result;
				if (typeof content !== "string") {
					setError("Format de fichier non supporté.");
					setLoading(false);
					return;
				}

				await dbSet(`datasets-data-${newDataset.id}`, {
					type: "data",
					id: newDataset.id,
					name: newDataset.name,
					extension: newDataset.extension,
					content,
					size: newDataset.size,
				});

				setLoading(false);
				router.push(`/analysis/${newDataset.id}`);
			};
			reader.onerror = () => {
				setError("Erreur lors de la lecture du fichier.");
				setLoading(false);
			};
			reader.readAsText(file);
		} catch (err) {
			console.error(err);
			setError("Erreur lors de l'enregistrement du dataset.");
			setLoading(false);
		}
	};

	function formatBytes(bytes: number) {
		if (bytes === 0) return "0 B";
		const k = 1024;
		const sizes = ["B", "KB", "MB", "GB"];
		const i = Math.floor(Math.log(bytes) / Math.log(k));
		return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
	}

	return (
		<div className="w-full max-w-2xl mx-auto">
			{/* Explanatory section: purpose of pattern mining and sampling */}
			<div
				onDragOver={handleDragOver}
				onDragLeave={handleDragLeave}
				onDrop={handleDrop}
				className={`relative border-2 border-dashed border-slate-400/20 rounded-xl p-8 text-center transition-all ${
					isDragging
						? "border-accent bg-accent/5"
						: "border-border hover:border-slate-400/40 hover:bg-slate-900/5"
				}`}
			>
				<div className="flex flex-col items-center gap-3">
					<div className="p-3 rounded-lg bg-slate-100/10">
						<Upload className="w-8 h-8 text-slate-100" />
					</div>
					<div>
						<h3 className="text-lg font-semibold text-foreground mb-1">
							Upload Your Dataset
						</h3>
						<p className="text-sm text-muted-foreground mb-2">
							Drag and drop your CSV, JSON or TXT file here.
						</p>
						<p className="text-xs text-muted-foreground/80">
							We provide a quick preview and a small validation step before
							processing.
						</p>
					</div>

					<div className="flex items-center gap-2">
						<Button
							onClick={() => fileInputRef.current?.click()}
							variant="default"
							className="bg-slate-200 hover:bg-slate-300 text-slate-900"
						>
							Choose File
						</Button>
						{loading && (
							<span className="text-sm text-muted-foreground">Reading…</span>
						)}
					</div>

					<input
						ref={fileInputRef}
						type="file"
						onChange={(e) => processFile(e.target.files?.[0] ?? null)}
						className="hidden"
						accept=".csv,.json,.txt"
					/>
				</div>
			</div>

			{error && (
				<Card className="mt-4 border-destructive/50 bg-destructive/5">
					<div className="flex items-center gap-3 p-4">
						<AlertCircle className="w-5 h-5 text-destructive" />
						<p className="text-sm text-destructive">{error}</p>
					</div>
				</Card>
			)}
		</div>
	);
}
