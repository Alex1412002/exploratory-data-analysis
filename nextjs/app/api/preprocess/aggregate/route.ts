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

	const { id, cleaned_file_path } = await req.json();

	if (!id) {
		return NextResponse.json({ error: "Missing id" }, { status: 400 });
	}

	if (!cleaned_file_path) {
		return NextResponse.json(
			{ error: "Missing clean_file_path" },
			{ status: 400 }
		);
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

	if (!item_column) {
		return NextResponse.json(
			{ error: "Item column could not be determined" },
			{ status: 400 }
		);
	}

	const response = await fetch(`${FAST_API_URL}/preprocessing/aggregate`, {
		method: "POST",
		headers: {
			"Content-Type": "application/json",
		},
		body: JSON.stringify({
			bucket_name: "eda",
			file_path: cleaned_file_path,
			data_type:
				header.data_type == "sequentiel" ? "sequential" : "transactional",
			file_type: header.file_type == "spmf" ? "spmf" : "json",
			transaction_column: header.data_type == "transactionnel" ? header.group_by_columns : null,
			sequence_column: header.data_type == "sequentiel" ? header.group_by_columns : null,
			sequence_position_column: header.data_type == "sequentiel" ? header.order_by_column : null,
			items_columns: [item_column],
		}),
	});

	if (!response.ok) {
		console.error("Failed to aggregate:", response.statusText);
		return NextResponse.json(
			{ error: `Failed to aggregate: ${response.statusText}` },
			{ status: response.status }
		);
	}
	const data = await response.json();
	await prisma.datasetHeader.update({
		where: { id },
		data: { preprocessing: "DONE" },
	});

	return NextResponse.json(data, { status: 200 });
}
