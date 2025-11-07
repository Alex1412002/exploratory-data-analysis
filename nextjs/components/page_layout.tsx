"use client";

import { Dispatch, SetStateAction, useState } from "react";
import Logo from "./logo";
import TopMenu from "./top-menu";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

interface PageProps {
	children?: React.ReactNode;
	currentPage: string;
	onAnalysisButtonClick?: Dispatch<
		SetStateAction<"content" | "insights" | "patternsetup">
	>;
}

const Page = ({ children, currentPage, onAnalysisButtonClick }: PageProps) => {
	// CRITICAL: QueryClient must be created in useState to avoid hydration mismatch
	const [queryClient] = useState(() => new QueryClient());
	return (
		<QueryClientProvider client={queryClient}>
			<div className="h-full bg-background p-4">
				<div className="sticky top-0 z-40 border-b border-border/40 bg-background/80 backdrop-blur-sm flex items-start">
					<Logo />
					<TopMenu
						currentPage={currentPage}
						onAnalysisButtonClick={onAnalysisButtonClick}
					/>
				</div>

				<main className="max-w-7xl mx-auto px-6 py-8 h-full">
					<div className="h-full">{children}</div>
				</main>
			</div>
		</QueryClientProvider>
	);
};

export default Page;
