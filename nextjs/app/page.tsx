"use client";

import Page from "@/components/page-layout";
import Lobby from "./lobby";

export default function HomePage() {
	return (
		<Page currentPage="lobby">
			<Lobby />
		</Page>
	);
}
