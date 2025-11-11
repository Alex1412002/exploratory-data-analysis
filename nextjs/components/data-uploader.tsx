"use client";

import { useState, useRef } from "react";
import { Upload, AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { useUploadDataset } from "@/hooks/use-upload-dataset";
import { useRouter } from "next/navigation";

export function DataUploader() {
	const [isDragging, setIsDragging] = useState(false);
	const [error, setError] = useState("");
	const fileInputRef = useRef<HTMLInputElement>(null);
	const uploadDataset = useUploadDataset();
	const router = useRouter();

	const processFile = async (file: File | null) => {
		if (!file) return;
		setError("");

		try {
			const result = await uploadDataset.mutateAsync({ file });
			// on utilise l'id local (numérique) pour rester cohérent avec ta route d’analyse
			router.push(`/analysis/${result.localHeader.id}`);
		} catch (err) {
			console.error(err);
			setError("Erreur lors de l'upload du dataset.");
		}
	};

	const busy = uploadDataset.isPending;

	return (
		<div className="w-full max-w-2xl mx-auto">
			<div
				onDragOver={(e) => {
					e.preventDefault();
					setIsDragging(true);
				}}
				onDragLeave={(e) => {
					e.preventDefault();
					setIsDragging(false);
				}}
				onDrop={(e) => {
					e.preventDefault();
					setIsDragging(false);
					const f = e.dataTransfer?.files?.[0] ?? null;
					void processFile(f);
				}}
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
					</div>

					<Button
						onClick={() => fileInputRef.current?.click()}
						variant="default"
						className="bg-slate-200 hover:bg-slate-300 text-slate-900"
						disabled={busy}
					>
						{busy ? "Import..." : "Choose File"}
					</Button>

					<input
						ref={fileInputRef}
						type="file"
						onChange={(e) => void processFile(e.target.files?.[0] ?? null)}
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
export default DataUploader;
