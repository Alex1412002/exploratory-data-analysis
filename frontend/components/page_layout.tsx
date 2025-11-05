import Logo from "./logo";
import TopMenu from "./top-menu";

interface PageProps {
	children?: React.ReactNode;
	currentPage: string;
	onContentClick?: () => void;
}

const Page = ({ children, currentPage, onContentClick }: PageProps) => {
	return (
		<div className="min-h-screen bg-background p-4">
			<div className="sticky top-0 z-40 border-b border-border/40 bg-background/80 backdrop-blur-sm flex items-start">
				<Logo />
				<TopMenu currentPage={currentPage} onContentClick={onContentClick} />
			</div>

			<main className="max-w-7xl mx-auto px-6 py-8">
				<div className="min-h-[60vh]">{children}</div>
			</main>
		</div>
	);
};

export default Page;
