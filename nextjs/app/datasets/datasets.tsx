"use client";

import { DataUploader } from "@/components/data-uploader";
import { Card } from "@/components/ui/card";
import { useGetDatasetHeaders } from "@/hooks/use-get-dataset-headers";
import { useRouter } from "next/navigation";
import type { DatasetHeader } from "../types/dataset";

const Datasets = () => {
	const { data: datasets = [], isLoading } = useGetDatasetHeaders();
	const router = useRouter();

	const formatDate = (dateStr?: string) => {
		if (!dateStr) return "Date inconnue";
		const d = new Date(dateStr);
		if (Number.isNaN(d.getTime())) return "Date inconnue";
		return d.toLocaleString("fr-FR", {
			day: "2-digit",
			month: "short",
			year: "numeric",
			hour: "2-digit",
			minute: "2-digit",
		});
	};

	return (
		<div className="space-y-6">
			<div className="flex items-center justify-between gap-4">
				<div>
					<h1 className="text-2xl font-bold">Mes datasets</h1>
					<p className="text-sm text-muted-foreground">
						Gérez vos fichiers importés et retrouvez-les facilement.
					</p>
				</div>
			</div>

			{isLoading ? (
				// petit état de chargement
				<div className="space-y-4">
					<div className="rounded-lg border border-dashed p-8 text-center">
						<p className="text-sm text-muted-foreground">
							Chargement de vos datasets…
						</p>
					</div>
				</div>
			) : datasets.length === 0 ? (
				<div className="rounded-lg border border-dashed p-8 text-center">
					<p className="text-lg font-medium">
						Vous n&apos;avez pas encore de datasets.
					</p>
					<p className="text-sm text-muted-foreground mb-4">
						Importez un premier fichier pour commencer.
					</p>
					<DataUploader />
				</div>
			) : (
				<>
					<DataUploader />
					<div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
						{datasets.map((dataset) => (
							<Card
								key={dataset.id}
								className="rounded-lg border bg-card p-4 bg-slate-100/10 border-none cursor-pointer hover:bg-slate-100/20 transition-colors"
								onClick={() => router.push(`/analysis/${dataset.id}`)}
							>
								<div className="space-y-3">
									<div className="flex items-start justify-between gap-2">
										<h2 className="font-semibold leading-tight break-all">
											{dataset.name}
										</h2>
									</div>
									<div className="flex items-center gap-4 text-xs text-muted-foreground">
										<span>Importé le {formatDate(dataset.createdAt)}</span>
										<span>•</span>
										<span>{dataset.size}</span>
									</div>
								</div>
							</Card>
						))}
					</div>
				</>
			)}
		</div>
	);
};

export default Datasets;
