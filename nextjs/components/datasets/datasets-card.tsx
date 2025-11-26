import {
	AlertDialog,
	AlertDialogTrigger,
	AlertDialogContent,
	AlertDialogHeader,
	AlertDialogTitle,
	AlertDialogDescription,
	AlertDialogFooter,
	AlertDialogCancel,
	AlertDialogAction,
} from "@/components/ui/alert-dialog";
import { Card } from "@/components/ui/card";
import { X } from "lucide-react";
import { useRouter } from "next/navigation";
import { DatasetHeader } from "@/app/types/dataset";
import { Badge } from "../ui/badge";

interface DatasetCardProps {
	dataset: DatasetHeader;
	onDelete: (id: string) => void;
}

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

function formatBytes(bytes: number) {
	if (bytes === 0) return "0 B";
	const k = 1024;
	const sizes = ["B", "KB", "MB", "GB"];
	const i = Math.floor(Math.log(bytes) / Math.log(k));
	return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
}

export function DatasetCard({ dataset, onDelete }: DatasetCardProps) {
	const router = useRouter();

	return (
		<AlertDialog>
			<Card
				className="group relative rounded-lg border bg-card p-4 bg-slate-100/10 border-none cursor-pointer hover:bg-slate-100/20 transition-colors"
				onClick={() => router.push(`/analysis/${dataset.id}`)}
			>
				{/* Bouton croix */}
				<AlertDialogTrigger asChild>
					<button
						className="absolute -top-2 bg-[#46464a] -right-2 opacity-0 group-hover:opacity-100 transition-opacity hover:bg-[#646468] text-destructive z-10 rounded-full p-1 border border-[#86868b]"
						onClick={(e) => e.stopPropagation()} // évite le clic qui ouvre la page
					>
						<X className="w-4 h-4 text-slate-100" />
					</button>
				</AlertDialogTrigger>

				<div className="space-y-3">
					<div className="flex items-start justify-between gap-2">
						<h2 className="font-semibold leading-tight break-all">
							{dataset.name}
						</h2>
						<div className="flex gap-x-2">
							<Badge>{dataset.data_type}</Badge>
							<Badge>{dataset.file_type}</Badge>
						</div>
					</div>
					<div className="flex items-center gap-4 text-xs text-muted-foreground">
						<span>Importé le {formatDate(dataset.createdAt)}</span>
						<span>•</span>
						<span>{formatBytes(dataset.size)}</span>
					</div>
				</div>
			</Card>

			{/* Modale de confirmation */}
			<AlertDialogContent className="bg-[#46464a]">
				<AlertDialogHeader>
					<AlertDialogTitle>Supprimer ce dataset ?</AlertDialogTitle>
					<AlertDialogDescription>
						Cette action ne peut pas être annulée. Cela supprimera
						définitivement ce dataset et toutes ses analyses associées.
					</AlertDialogDescription>
				</AlertDialogHeader>
				<AlertDialogFooter>
					<AlertDialogCancel className="bg-slate-100/10 hover:bg-slate-100/20 text-slate-100">
						Annuler
					</AlertDialogCancel>
					<AlertDialogAction
						className="bg-red-500/70 hover:bg-red-500/80"
						onClick={() => onDelete(dataset.id)}
					>
						Supprimer
					</AlertDialogAction>
				</AlertDialogFooter>
			</AlertDialogContent>
		</AlertDialog>
	);
}
