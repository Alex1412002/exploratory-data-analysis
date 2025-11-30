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
    const runId = body?.runId as string | undefined;
    let datasetId = body?.datasetId as string | undefined;
    let filePath = body?.filePath as string | undefined;

    if (runId) {
      const miningRunRepo = (prisma as unknown as { miningRun?: any })
        .miningRun;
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
      datasetId = run.datasetId;
      filePath = run.minedFilePath;
    }

    if (!datasetId || !filePath) {
      return NextResponse.json(
        { error: "datasetId and filePath are required" },
        { status: 400 }
      );
    }

    const header = await prisma.datasetHeader.findFirst({
      where: { id: datasetId, ownerId: session.user.id },
    });

    if (!header) {
      return NextResponse.json({ error: "Dataset not found" }, { status: 404 });
    }

    if (!FAST_API_URL) {
      return NextResponse.json(
        { error: "FAST_API_URL is not configured" },
        { status: 500 }
      );
    }

    const url = new URL(`${FAST_API_URL}/mining/result`);
    url.searchParams.set("bucket_name", BUCKET_NAME);
    url.searchParams.set("file_path", filePath);

    const response = await fetch(url, { method: "GET" });
    const resultText = await response.text();
    const truncateFloats = (obj: unknown): unknown => {
      if (typeof obj === 'number') {
        return Number.isInteger(obj) ? obj : Number(obj.toFixed(3));
      }
      if (Array.isArray(obj)) {
        return obj.map(truncateFloats);
      }
      if (typeof obj === 'object' && obj !== null) {
        return Object.fromEntries(
          Object.entries(obj).map(([key, value]) => [key, truncateFloats(value)])
        );
      }
      return obj;
    };

    let result: unknown;
    try {
      const parsed = resultText ? JSON.parse(resultText) : {};
      result = truncateFloats(parsed);
    } catch (error) {
      result = { raw: resultText };
    }

    if (!response.ok) {
      const errorMessage =
        typeof result === "object" && result !== null && "detail" in result
          ? (result as { detail: string }).detail
          : "Unable to load mining result";
      return NextResponse.json(
        { error: errorMessage },
        { status: response.status }
      );
    }

    // Le backend retourne directement un tableau de motifs
    // On le transforme au format attendu par le frontend
    const patterns = Array.isArray(result) ? result : [];
    const columns = patterns.length > 0 ? Object.keys(patterns[0]) : [];

    const formattedResult = {
      dataframe: patterns,
      columns,
      row_count: patterns.length,
    };

    return NextResponse.json(formattedResult, { status: 200 });
  } catch (error) {
    console.error("[MINING_RESULT]", error);
    return NextResponse.json(
      { error: "Internal server error" },
      { status: 500 }
    );
  }
}
