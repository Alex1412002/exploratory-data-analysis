const Logo = () => {
	return (
		<div className="flex items-center justify-between px-6">
			<div className="flex items-center gap-3">
				<div className="h-10 w-10 flex items-center justify-center rounded-lg">
					<img
						src="/logo.png"
						alt="Logo"
						className="max-h-full max-w-full object-contain"
					/>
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
