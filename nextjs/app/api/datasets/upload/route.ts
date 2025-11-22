// app/api/datasets/route.ts
import { NextRequest, NextResponse } from "next/server";
import { uploadToS3 } from "@/lib/s3";
import { prisma } from "@/prisma/client";
import { getServerSession } from "next-auth";
import { authOptions } from "../../auth/auth-options";

function uniqueId() {
	return Date.now().toString(36) + Math.random().toString(36).slice(2);
}


export async function POST(req: NextRequest) {
	try {
		const body = await req.json();
		const session = await getServerSession(authOptions);

		if (!session || !session.user) {
			return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
		}

		const { header, content, filename } = body as {
			header: {
				name: string;
				extension: string;
				size: number;
			};
			content: string;
			filename?: string;
		};

		if (!header || !content) {
			return NextResponse.json(
				{ error: "header and content are required" },
				{ status: 400 }
			);
		}

		const userId = session.user.id;
		const id = uniqueId();

		// 1) on envoie le fichier sur S3
		const key = `datasets/${id}-${filename ?? "dataset"}.txt`;
		await uploadToS3({
			key,
			body: content,
			contentType: "text/plain",
		});

		// 2) on crée le header en base
		const createdHeader = await prisma.datasetHeader.create({
			data: {
				id,
				name: header.name,
				extension: header.extension,
				size: header.size,
				s3Key: key,
				ownerId: userId,
			},
		});

		return NextResponse.json(
			{
				header: createdHeader,
			},
			{ status: 201 }
		);
	} catch (err) {
		console.error(err);
		return NextResponse.json(
			{ error: "Internal server error" },
			{ status: 500 }
		);
	}
}
