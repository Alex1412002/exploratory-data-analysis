// app/api/mining/run/route.ts
import { NextResponse } from "next/server";
import { getServerSession } from "next-auth";
import { authOptions } from "../../auth/auth-options";
import { prisma } from "@/prisma/client";

const FAST_API_URL = process.env.FAST_API_URL;

export async function POST(req: Request) {
  const session = await getServerSession(authOptions);
  if (!session?.user?.id) return NextResponse.json({ error: "Unauthorized" }, { status: 401 });

  const { datasetId, algo, params } = await req.json() as {
    datasetId: string;
    algo: "apriori" | "fpgrowth" | "prefixspan";
    params?: Record<string, unknown>;
  };

  if (!datasetId || !algo) {
    return NextResponse.json({ error: "Missing datasetId or algo" }, { status: 400 });
  }

  const header = await prisma.datasetHeader.findFirst({
    where: { id: datasetId, ownerId: session.user.id },
  });
  if (!header) return NextResponse.json({ error: "Not found" }, { status: 404 });

  const response = await fetch(`${FAST_API_URL}/mining/${algo}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      bucket_name: "eda",
      file_path: header.s3Key,
      data_type: header.data_type === "sequentiel" ? "sequential" : "transactional",
      ...params,
    }),
  });

  if (!response.ok) {
    const error = await response.text();
    return NextResponse.json({ error }, { status: response.status });
  }
  const result = await response.json();
  return NextResponse.json(result, { status: 200 });
}