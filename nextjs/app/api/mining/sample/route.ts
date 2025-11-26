import { getServerSession } from "next-auth";
import { authOptions } from "../../auth/auth-options";
import { NextResponse } from "next/server";
import { prisma } from "@/prisma/client";

const FAST_API_URL = process.env.FAST_API_URL || "http://localhost:8001";
const BUCKET_NAME = process.env.MINIO_BUCKET_NAME || "eda";

export async function POST(request: Request) {
  const session = await getServerSession(authOptions);
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const body = await request.json();
  const { runId, feedback, k = 50, strategy = "composite" } = body;

  if (!runId) {
    return NextResponse.json({ error: "runId is required" }, { status: 400 });
  }

  // Resolve runId to file_path
  const miningRun = await prisma.miningRun.findUnique({
    where: { id: runId },
  });

  if (!miningRun || !miningRun.minedFilePath) {
    return NextResponse.json(
      { error: "Mining run not found" },
      { status: 404 }
    );
  }

  const response = await fetch(`${FAST_API_URL}/sampling/refine`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      bucket_name: BUCKET_NAME,
      file_path: miningRun.minedFilePath,
      feedback,
      k,
      strategy,
    }),
  });

  const data = await response.json();
  return NextResponse.json(data, { status: response.status });
}
