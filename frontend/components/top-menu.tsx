import { useRouter } from "next/navigation";
import { Navbar, NavItem, NavSeparator, NavSpacer } from "./ui/navbar";

interface TopMenuProps {
	currentPage: string;
	onContentClick?: () => void;
}

const TopMenu = ({ currentPage, onContentClick }: TopMenuProps) => {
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
						onClick={onContentClick}
					>
						Contenu
					</NavItem>
				</>
			)}
		</Navbar>
	);
};

export default TopMenu;
