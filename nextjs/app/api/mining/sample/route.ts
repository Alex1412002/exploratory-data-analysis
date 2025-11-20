import { NextResponse } from "next/server";
import { getServerSession } from "next-auth";
import { authOptions } from "../../auth/auth-options";
import { prisma } from "@/prisma/client";

const FAST_API_URL = process.env.FAST_API_URL;
const BUCKET_NAME = process.env.S3_BUCKET ?? process.env.MINIO_BUCKET ?? "eda";

export async function POST(req: Request) {
  try {
    const session = await getServerSession(authOptions);
    if (!session?.user?.id) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    const body = await req.json();
    const { runId, feedback, k } = body;

    if (!runId) {
      return NextResponse.json({ error: "runId is required" }, { status: 400 });
    }

    // Resolve run to get file path
    const miningRunRepo = (prisma as unknown as { miningRun?: any }).miningRun;
    if (!miningRunRepo) {
      return NextResponse.json(
        { error: "MiningRun repository unavailable" },
        { status: 500 }
      );
    }

    const run = await miningRunRepo.findFirst({
      where: { id: runId, dataset: { ownerId: session.user.id } },
    });

    if (!run?.minedFilePath) {
      return NextResponse.json(
        { error: "Run introuvable ou sans fichier" },
        { status: 404 }
      );
    }

    if (!FAST_API_URL) {
      return NextResponse.json(
        { error: "FAST_API_URL is not configured" },
        { status: 500 }
      );
    }

    // Construct payload for Python Backend
    const payload = {
      bucket_name: BUCKET_NAME,
      file_path: run.minedFilePath,
      feedback: feedback,
      k: k || 50,
      strategy: "composite",
    };

    const response = await fetch(`${FAST_API_URL}/sampling/refine`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const result = await response.json();

    if (!response.ok) {
      return NextResponse.json(
        { error: result.detail || "Error during sampling" },
        { status: response.status }
      );
    }

    return NextResponse.json(result, { status: 200 });
  } catch (error) {
    console.error("[MINING_SAMPLE]", error);
    return NextResponse.json(
      { error: "Internal server error" },
      { status: 500 }
    );
  }
}
