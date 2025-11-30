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
  "gdps",
  "cssampling"
]);

export async function POST(req: Request) {
  const miningRunRepo = (prisma as unknown as { miningRun?: any }).miningRun;
  let runRecordId: string | null = null;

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
    // remove extension .txt at the end
    let s3_id = header.s3Key.split("/")[1];
    s3_id = s3_id.replace(/\.txt$/, "");
    // Le backend attend le fichier aggregated (avec transaction_id et item en liste)
    const s3_root = "aggregated/";
    const prefix = header.file_type === "csv" ? "_cleaned" : ""
    const file_path =  s3_root + s3_id + prefix + "_aggregated.json";
    const type =
      header.data_type === "sequentiel" ? "sequential" : "transactional";
    const endpoint = type === "sequential" ? "sequential" : "transactional";

    const payload = {
      bucket_name: BUCKET_NAME,
      file_path,
      data_type: type,
      algorithm_to_use: algo,
      ...params,
    };

    if (!miningRunRepo) {
      throw new Error("MiningRun repository is not available. Run migrations?");
    }

    const runRecord = await miningRunRepo.create({
      data: {
        datasetId,
        algorithm: algo,
        status: "RUNNING",
        params,
      },
    });
    runRecordId = runRecord.id;

    let response;

    if (algo === "gdps") {
      console.log(params)
      const b = {
        k: params.max_patterns,
        m: params.m ?? 1,
        mu: params.mu ?? null,
        alpha: params.alpha ?? null,
        u_norm: params.u_norm ?? "u_leq_M",
        bucket_name: BUCKET_NAME,
        file_path,
        data_type: type,
        file_type: "json",
        algorithm_to_use: "gdps",
        transaction_column: header.item_column
      }

      console.log(b)
      response = await fetch(`${FAST_API_URL}/output_pattern_sampling/transactional`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(b),
      })
    }
    else {
      response = await fetch(`${FAST_API_URL}/mining/${endpoint}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });
    }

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
      await miningRunRepo.update({
        where: { id: runRecord.id },
        data: {
          status: "FAILED",
          errorMessage:
            (parsedResult.error as string) ?? "Mining service error",
        },
      });
      return NextResponse.json(
        { error: (parsedResult.error as string) ?? "Mining service error" },
        { status: response.status }
      );
    }

    const minedFilePath = parsedResult.mined_file_path as string | undefined;
    await miningRunRepo.update({
      where: { id: runRecord.id },
      data: {
        status: "SUCCESS",
        minedFilePath,
        errorMessage: null,
      },
    });

    await prisma.datasetHeader.update({
      where: { id: datasetId },
      data: {
        hasMiningRun: true,
      },
    });

    return NextResponse.json(
      { ...parsedResult, runId: runRecord.id },
      { status: 200 }
    );
  } catch (error) {
    console.error("[MINING_RUN]", error);
    if (runRecordId && miningRunRepo) {
      await miningRunRepo
        .update({
          where: { id: runRecordId },
          data: {
            status: "FAILED",
            errorMessage:
              error instanceof Error ? error.message : "Unexpected error",
          },
        })
        .catch(() => undefined);
    }
    return NextResponse.json(
      { error: "Internal server error" },
      { status: 500 }
    );
  }
}
