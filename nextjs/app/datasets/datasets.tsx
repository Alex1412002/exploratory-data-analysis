"use client";

import { DataUploader } from "@/components/data-uploader";
import { useGetDatasetHeaders } from "@/hooks/use-get-dataset-headers";
import { DatasetCard } from "@/components/datasets/datasets-card";
import { useDeleteDataset } from "@/hooks/use-delete-dataset";

const Datasets = () => {
	const { data: datasets = [], isLoading } = useGetDatasetHeaders();
	const { mutate: deleteDataset } = useDeleteDataset();

	const handleDeleteDataset = async (id: string) => {
		deleteDataset(id);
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
							<DatasetCard
								key={dataset.id}
								dataset={dataset}
								onDelete={handleDeleteDataset}
							/>
						))}
					</div>
				</>
			)}
		</div>
	);
};

export default Datasets;
