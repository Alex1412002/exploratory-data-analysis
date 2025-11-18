import { NextResponse } from "next/server";
import { getServerSession } from "next-auth";
import { authOptions } from "../../auth/auth-options";
import { prisma } from "@/prisma/client";

const FAST_API_URL = process.env.FAST_API_URL;
const BUCKET_NAME = process.env.S3_BUCKET ?? process.env.MINIO_BUCKET ?? "eda";

const SUPPORTED_ALGOS = new Set([
  "apriori",
  "eclat",
  "fpgrowth",
  "prefixspan",
  "spade",
  "spam",
]);

export async function POST(req: Request) {
  try {
    const session = await getServerSession(authOptions);
    if (!session?.user?.id) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    const body = await req.json();
    const datasetId = body?.datasetId as string | undefined;
    const algoInput = body?.algo as string | undefined;
    const params = (body?.params ?? {}) as Record<string, unknown>;

    if (!datasetId || !algoInput) {
      return NextResponse.json(
        { error: "datasetId and algo are required" },
        { status: 400 }
      );
    }

    const algo = algoInput.toLowerCase();
    if (!SUPPORTED_ALGOS.has(algo)) {
      return NextResponse.json(
        { error: `Unsupported algorithm: ${algoInput}` },
        { status: 400 }
      );
    }

    const header = await prisma.datasetHeader.findFirst({
      where: { id: datasetId, ownerId: session.user.id },
    });

    if (!header) {
      return NextResponse.json({ error: "Dataset not found" }, { status: 404 });
    }

    if (!header.s3Key) {
      return NextResponse.json(
        { error: "Dataset storage key missing" },
        { status: 400 }
      );
    }

    if (!FAST_API_URL) {
      return NextResponse.json(
        { error: "FAST_API_URL is not configured" },
        { status: 500 }
      );
    }

    const type =
      header.data_type === "sequentiel" ? "sequential" : "transactional";
    const endpoint = type === "sequential" ? "sequential" : "transactional";
    const payload = {
      bucket_name: BUCKET_NAME,
      file_path: header.s3Key,
      data_type: type,
      algorithm_to_use: algo,
      ...params,
    };

    const response = await fetch(`${FAST_API_URL}/mining/${endpoint}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const resultText = await response.text();
    let result: unknown;
    try {
      result = resultText ? JSON.parse(resultText) : {};
    } catch (parseError) {
      result = { raw: resultText };
    }

    const parsedResult =
      typeof result === "object" && result !== null
        ? (result as Record<string, unknown>)
        : {};

    if (!response.ok) {
      return NextResponse.json(
        { error: (parsedResult.error as string) ?? "Mining service error" },
        { status: response.status }
      );
    }

    return NextResponse.json(parsedResult, { status: 200 });
  } catch (error) {
    console.error("[MINING_RUN]", error);
    return NextResponse.json(
      { error: "Internal server error" },
      { status: 500 }
    );
  }
}
