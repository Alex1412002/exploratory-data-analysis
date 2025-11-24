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

	const columns = header.columns as string[];
	const usefulColumns = header.usefulColumns as number[];
	let item_column = null as string | null;
	columns.forEach((col, i) => {
		if (
			!item_column &&
			usefulColumns.includes(i) &&
			col !== header.group_by_columns &&
			col !== header.order_by_column
		) {
			item_column = col;
		}
	});

	const response = await fetch(`${FAST_API_URL}/preprocessing/clean`, {
		method: "POST",
		headers: {
			"Content-Type": "application/json",
		},
		body: JSON.stringify({
			bucket_name: "eda",
			file_path: header.s3Key,
			data_type:
				header.data_type == "sequentiel" ? "sequential" : "transactional",
			file_type: "csv",
			min_length: header.min_length,
			remove_duplicates: header.remove_duplicates,
			remove_missing: header.remove_missing,
			normalize_names: header.normalize_names,
			transaction_column: header.data_type == "transactionnel" ? header.group_by_columns : null,
			sequence_column: header.data_type == "sequentiel" ? header.group_by_columns : null,
			sequence_position_column: header.data_type == "sequentiel" ? header.order_by_column : null,
			items_columns: [item_column],
		}),
	});

	if (!response.ok) {
		console.error("Failed to clean:", response.statusText);
		return NextResponse.json(
			{ error: `Failed to clean: ${response.statusText}` },
			{ status: response.status }
		);
	}
	const data = await response.json();

	return NextResponse.json(data, { status: 200 });
}
