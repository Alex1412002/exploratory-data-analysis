"use client";

import { DataUploader } from "@/components/data-uploader";
import Page from "@/components/page_layout";
import Goal from "@/components/root/goal";
import { useRouter } from "next/navigation";

export default function Home() {
	const router = useRouter();

	return (
		<Page currentPage="lobby">
			<Goal />
			<DataUploader />
		</Page>
	);
}
