// app/api/datasets/dataset-headers/route.ts
import { NextResponse } from "next/server";
import { getServerSession } from "next-auth";
import { authOptions } from "../../auth/auth-options"; // adapte le chemin
import { prisma } from "@/prisma/client";
import { Prisma } from "@/lib/generated/prisma/client";

// GET → tous les headers du user
export async function GET() {
	const session = await getServerSession(authOptions);
	if (!session?.user?.id) {
		return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
	}

	const headers = await prisma.datasetHeader.findMany({
		where: { ownerId: session.user.id },
		orderBy: { createdAt: "desc" },
	});

	return NextResponse.json(headers, { status: 200 });
}

// POST → un header précis (body: { id })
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

	return NextResponse.json(header, { status: 200 });
}

// PUT → update un header
export async function PUT(req: Request) {
	const session = await getServerSession(authOptions);
	if (!session?.user?.id) {
		return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
	}

	const body = await req.json();
	const {
		id,
		name,
		columns,
		usefulColumns,
		data_type,
	}: {
		id?: string;
		name?: string;
		columns?: unknown;
		usefulColumns?: unknown;
		data_type?: string | null;
	} = body;

	if (!id) {
		return NextResponse.json({ error: "Missing id" }, { status: 400 });
	}

	// vérifier que ça appartient bien au user
	const existing = await prisma.datasetHeader.findFirst({
		where: {
			id,
			ownerId: session.user.id,
		},
	});

	if (!existing) {
		return NextResponse.json({ error: "Not found" }, { status: 404 });
	}

	// normalisation pour Prisma
	const normalizedColumns =
		typeof columns === "undefined"
			? undefined // ne pas toucher au champ
			: columns === null
			? Prisma.JsonNull // on veut vraiment mettre null
			: Array.isArray(columns)
			? (columns as Prisma.InputJsonValue) // string[] ou autre array
			: (columns as Prisma.InputJsonValue); // au pire, c’est du JSON

	const normalizedUsefulColumns =
		typeof usefulColumns === "undefined"
			? undefined
			: usefulColumns === null
			? Prisma.JsonNull
			: Array.isArray(usefulColumns)
			? (usefulColumns as Prisma.InputJsonValue)
			: (usefulColumns as Prisma.InputJsonValue);

	const updated = await prisma.datasetHeader.update({
		where: { id },
		data: {
			// si name est undefined, on ne touche pas
			...(typeof name !== "undefined" ? { name } : {}),
			...(typeof data_type !== "undefined" ? { data_type } : {}),
			...(typeof normalizedColumns !== "undefined"
				? { columns: normalizedColumns }
				: {}),
			...(typeof normalizedUsefulColumns !== "undefined"
				? { usefulColumns: normalizedUsefulColumns }
				: {}),
		},
	});

	return NextResponse.json(updated, { status: 200 });
}
