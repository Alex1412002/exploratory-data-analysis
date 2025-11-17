import { NextResponse } from "next/server";
import { getServerSession } from "next-auth";
import { authOptions } from "../../auth/auth-options"; // adapte le chemin
import { prisma } from "@/prisma/client";

const FAST_API_URL = process.env.FAST_API_URL;

export async function POST(req: Request) {
	const session = await getServerSession(authOptions);
	if (!session?.user?.id) {
		return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
	}

	const { id } = await req.json();

	if (!id) {
		return NextResponse.json({ error: "Missing id" }, { status: 400 });
	}

	const header = await prisma.datasetHeader.findFirst({
		where: {
			id,
			ownerId: session.user.id,
		},
	});

	if (!header) {
		return NextResponse.json({ error: "Not found" }, { status: 404 });
	}

	console.log("first header:", header.s3Key);

	const response_clean = await fetch(`${FAST_API_URL}/preprocessing/clean`, {
		method: "POST",
		headers: {
			"Content-Type": "application/json",
		},
		body: JSON.stringify({
			bucket_name: "eda",
			file_path: header.s3Key,
			data_type:
				header.data_type == "sequenciel" ? "sequential" : "transactional",
			format_type: "auto",
			min_length: header.min_length,
			remove_duplicates: header.remove_duplicates,
			remove_missing: header.remove_missing,
			normalize_names: header.normalize_names,
		}),
	});

	if (!response_clean.ok) {
		console.error("Failed to clean:", response_clean.statusText);
		return NextResponse.json(
			{ error: `Failed to clean: ${response_clean.statusText}` },
			{ status: 500 }
		);
	}
	const cleanData = await response_clean.json();

	const response_aggregate = await fetch(
		`${FAST_API_URL}/preprocessing/aggregate`,
		{
			method: "POST",
			headers: {
				"Content-Type": "application/json",
			},
			body: JSON.stringify({
				bucket_name: "eda",
				file_path: cleanData.cleaned_file_path,
				data_type:
					header.data_type == "sequenciel" ? "sequential" : "transactional",
				format_type: "auto",
				group_by_column: "transaction_id",
				item_column: "item",
			}),
		}
	);

	if (!response_aggregate.ok) {
		console.error("Failed to aggregate:", response_aggregate.statusText);
		return NextResponse.json(
			{ error: `Failed to aggregate: ${response_aggregate.statusText}` },
			{ status: 500 }
		);
	}
	const aggregateData = await response_aggregate.json();

	const response_binarize = await fetch(
		`${FAST_API_URL}/preprocessing/binarize`,
		{
			method: "POST",
			headers: {
				"Content-Type": "application/json",
			},
			body: JSON.stringify({
				bucket_name: "eda",
				file_path: aggregateData.aggregated_file_path,
				data_type:
					header.data_type == "sequenciel" ? "sequential" : "transactional",
				format_type: "auto",
				transaction_column: "transaction_id",
				item_columns: ["item"],
			}),
		}
	);

	if (!response_binarize.ok) {
		console.error("Failed to binarize:", response_binarize.statusText);
		return NextResponse.json(
			{ error: `Failed to binarize: ${response_binarize.statusText}` },
			{ status: 500 }
		);
	}
	const binarizeData = await response_binarize.json();

	return NextResponse.json(
		{
			clean: cleanData,
			aggregate: aggregateData,
			binarize: binarizeData,
		},
		{ status: 200 }
	);
}
