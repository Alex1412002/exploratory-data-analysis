"use client";

import { useRouter } from "next/navigation";
import { Navbar, NavItem, NavSeparator, NavSpacer } from "./ui/navbar";
import { signOut, useSession } from "next-auth/react";
import { Popover, PopoverContent, PopoverTrigger } from "./ui/popover";
import { Spinner } from "./ui/spinner";
import { LogOut } from "lucide-react";
import { Avatar, AvatarFallback, AvatarImage } from "./ui/avatar";
import { useEffect, useState } from "react";
import { cn } from "@/lib/utils";

interface TopMenuProps {
  currentPage: string;
  onAnalysisButtonClick?: (nextPanel: "content" | "mining" | "feedback") => void;
}

const colors = [
  ["#FFD700", "#FFA500"], // Gold to Orange
  ["#90EE90", "#32CD32"], // LightGreen to LimeGreen
  ["#ADD8E6", "#87CEEB"], // LightBlue to SkyBlue
  ["#DDA0DD", "#BA55D3"], // Plum to MediumPurple
  ["#F08080", "#CD5C5C"], // LightCoral to IndianRed
  ["#B0C4DE", "#778899"], // LightSteelBlue to LightSlateGray
  ["#FFB6C1", "#FF69B4"], // LightPink to HotPink
  ["#FFE4B5", "#FFDAB9"], // Moccasin to PeachPuff
  ["#E6E6FA", "#DDA0DD"], // Lavender to Plum
  ["#AFEEEE", "#40E0D0"], // PaleTurquoise to Turquoise

];

const TopMenu = ({ currentPage, onAnalysisButtonClick }: TopMenuProps) => {
  const router = useRouter();
  const { data: session } = useSession();
  const [color, setColor] = useState<string[] | null>(null);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const c = JSON.parse(localStorage.getItem("color") || "[]");
      if (c.length === 2) {
        setColor(c);
      }
      else {
        const new_c = colors[Math.floor(Math.random() * colors.length)];
        setColor(new_c);
        localStorage.setItem("color", JSON.stringify(new_c));
      }
    }
  }, []);

  const handleLogout = () => {
    signOut();
    router.push("auth/signin");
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
            <div className="flex items-center gap-2 p-2">
              <Avatar>
                <AvatarFallback
                  className={cn(!color && "opacity-0" )}
                  style={{
                    background: color ? `linear-gradient(to right, ${color[0]}, ${color[1]})` : "",
                  }}
                >
                </AvatarFallback>
              </Avatar>
              <div>{session ? `${session.user?.name}` : <Spinner />}</div>
            </div>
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
