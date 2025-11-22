import { useRouter } from "next/navigation";
import { Navbar, NavItem, NavSeparator, NavSpacer } from "./ui/navbar";
import { Dispatch, SetStateAction } from "react";
import { signOut, useSession } from "next-auth/react";
import { Popover, PopoverContent, PopoverTrigger } from "./ui/popover";
import { Spinner } from "./ui/spinner";
import { LogOut } from "lucide-react";

interface TopMenuProps {
  currentPage: string;
  onAnalysisButtonClick?: Dispatch<
    SetStateAction<"content" | "mining" | "feedback">
  >;
}

const TopMenu = ({ currentPage, onAnalysisButtonClick }: TopMenuProps) => {
  const router = useRouter();
  const { data: session } = useSession();

  const handleLogout = () => {
    signOut();
    router.push("/login");
  };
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
            selected={currentPage === "analysis-mining"}
            onClick={() => onAnalysisButtonClick?.("mining")}
          >
            Pattern mining
          </NavItem>
          <NavItem
            selected={currentPage === "analysis-feedback"}
            onClick={() => onAnalysisButtonClick?.("feedback")}
          >
            Feedback
          </NavItem>
        </>
      )}
      <NavSpacer />
      <NavItem>
        <Popover>
          <PopoverTrigger>
            {session ? `${session.user?.name}` : <Spinner />}
          </PopoverTrigger>

          <PopoverContent className="bg-[#303034] border border-slate-100/10 shrink mr-4 mt-2 w-auto min-w-fit p-1">
            <div
              className="text-red-500 cursor-pointer hover:bg-slate-100/20 px-2 py-1 rounded-md flex items-center gap-2"
              onClick={handleLogout}
            >
              <LogOut className="w-4 h-4" />
              <div className="text-sm">Se déconnecter</div>
            </div>
          </PopoverContent>
        </Popover>
      </NavItem>
    </Navbar>
  );
};

export default TopMenu;
