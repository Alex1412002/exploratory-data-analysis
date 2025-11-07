import { useRouter } from "next/navigation";
import { Navbar, NavItem, NavSeparator, NavSpacer } from "./ui/navbar";
import { Dispatch, SetStateAction } from "react";

interface TopMenuProps {
	currentPage: string;
	onAnalysisButtonClick?: Dispatch<SetStateAction<"content" | "insights" | "patternsetup">>;
}

const TopMenu = ({ currentPage, onAnalysisButtonClick }: TopMenuProps) => {
	const router = useRouter();
	return (
		<Navbar className="pt-1">
			<NavItem
				selected={currentPage === "lobby"}
				onClick={() => router.push("/")}
			>
				Accueil
			</NavItem>
			<NavItem
				selected={currentPage === "datasets"}
				onClick={() => router.push("/datasets")}
			>
				Mes datasets
			</NavItem>
			{currentPage.startsWith("analysis-") && (
				<>
					<NavSeparator />
					<NavItem
						selected={currentPage === "analysis-content"}
						onClick={() => onAnalysisButtonClick?.("content")}
					>
						Contenu
					</NavItem>
					<NavItem
						selected={currentPage === "analysis-patternsetup"}
						onClick={() => onAnalysisButtonClick?.("patternsetup")}
					>
						Pattern mining
					</NavItem>
				</>
			)}
		</Navbar>
	);
};

export default TopMenu;
