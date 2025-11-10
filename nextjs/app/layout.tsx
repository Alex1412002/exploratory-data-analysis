import type React from "react";
import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import { Suspense } from "react";
import { SessionProvider } from "next-auth/react";

const _geist = Geist({ subsets: ["latin"] });
const _geistMono = Geist_Mono({ subsets: ["latin"] });

export const metadata: Metadata = {
	title: "Pattern Mining Explorer",
	description: "Advanced pattern mining analysis and visualization platform",
	generator: "v0.app",
};

export default function RootLayout({
	children,
}: Readonly<{
	children: React.ReactNode;
}>) {
	return (
		<html lang="en" className="dark h-full w-full overflow-hidden">
			<body
				className={`font-sans antialiased bg-background text-foreground h-full w-full overflow-hidden`}
			>
				<SessionProvider>
					<Suspense>{children}</Suspense>
				</SessionProvider>
			</body>
		</html>
	);
}
