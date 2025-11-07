"use client";

import Page from "@/components/page_layout";
import Lobby from "./lobby";

export default function HomePage() {
	return (
		<Page currentPage="lobby">
			<Lobby />
		</Page>
	);
}
