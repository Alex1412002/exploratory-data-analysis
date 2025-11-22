import { BarChart3 } from "lucide-react";

const Logo = () => {
	return (
		<div className="flex items-center justify-between px-6">
			<div className="flex items-center gap-3">
				<div className="p-2 rounded-lg bg-slate-100/10">
					<BarChart3 className="w-6 h-6 text-slate-100" />
				</div>
				<div>
					<div className="flex flex-col">
						<h1 className="text-2xl font-bold text-foreground whitespace-nowrap">
							Pattern Mining
						</h1>
						<p className="text-sm text-muted-foreground">Explorer & Analyzer</p>
					</div>
				</div>
			</div>
		</div>
	);
};

export default Logo;
