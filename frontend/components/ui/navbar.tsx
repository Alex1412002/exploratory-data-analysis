import { cn } from "@/lib/utils";

interface NavbarProps {
	className?: string;
	children?: React.ReactNode;
}

interface NavItemProps {
	className?: string;
	onClick?: () => void;
	children?: React.ReactNode;
	selected?: boolean;
}

interface NavSeparatorProps {
	className?: string;
}

const NavItem = ({ className, onClick, children, selected }: NavItemProps) => {
	return (
		<div
			className={cn(
				`text-sm font-medium ${className} hover:bg-slate-400/40 px-2 py-1 rounded-md cursor-pointer transition-colors duration-200`,
				selected && "bg-slate-400/40"
			)}
			onClick={onClick}
		>
			{children}
		</div>
	);
};

const NavSpacer = () => {
	return <div className="flex-1" />;
};

const NavSeparator = ({ className }: NavSeparatorProps) => {
	return <div className={`w-px h-6 bg-slate-600 mx-2 ${className}`} />;
};

const Navbar = ({ className, children }: NavbarProps) => {
	return (
		<div className={`flex items-center space-x-2 ${className}`}>{children}</div>
	);
};

export { Navbar, NavItem, NavSeparator, NavSpacer };
