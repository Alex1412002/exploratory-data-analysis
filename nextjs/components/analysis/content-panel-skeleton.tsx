import { Skeleton } from "../ui/skeleton";

const ContentPanelSkeleton = () => {
	return (
		<div className="flex flex-col h-full space-y-4">
			{/* Header skeleton */}
			<div className="flex justify-between gap-4">
				<div className="flex gap-4 items-center">
					<div className="text-2xl font-bold">
						<Skeleton className="rounded-full h-8 w-96 bg-slate-100/10" />
					</div>
					<div className="text-slate-100/60 pt-1">
						<Skeleton className="h-6 w-36 bg-slate-100/10 rounded-full" />
					</div>
					<Skeleton className="h-8 w-8 rounded bg-slate-100/10" />
				</div>
			</div>

			{/* Body skeleton qui doit s'étendre */}
			<div className="flex-1">
				<Skeleton className="h-[90%] w-full bg-slate-100/10 rounded-lg" />
			</div>
		</div>
	);
};

export default ContentPanelSkeleton;
