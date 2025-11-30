import { getServerSession } from "next-auth";
import { authOptions } from "../../auth/auth-options";
import { NextResponse } from "next/server";
import { prisma } from "@/prisma/client";
import { RunSamplingStatus } from "@/lib/generated/prisma/enums";

const FAST_API_URL = process.env.FAST_API_URL;
const BUCKET_NAME = process.env.MINIO_BUCKET_NAME;

export async function POST(request: Request) {
  const session = await getServerSession(authOptions);
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const body = await request.json();
  const { runId, k = 50, strategy = "composite" } = body;

  if (!runId) {
    return NextResponse.json({ error: "runId is required" }, { status: 400 });
  }

  // Resolve runId to file_path
  const miningRun = await prisma.miningRun.findUnique({
    where: { id: runId },
  });

  const feedback = await prisma.feedback.findFirst({
    where: { datasetId: miningRun?.datasetId },
  });

  if (!miningRun || !miningRun.minedFilePath) {
    
    return NextResponse.json(
      { error: "Mining run not found" },
      { status: 404 }
    );
  }

  console.log("Mining run found:", miningRun);

  const b = JSON.stringify({
      bucket_name: "eda",
      file_path: miningRun.minedFilePath,
      feedback: feedback?.feedback ?? [],
      k,
      strategy,
      data_type: "json",
      file_type: "auto",
    })

    console.log("Sending payload to FastAPI:", JSON.parse(b));

  const response = await fetch(`${FAST_API_URL}/sampling/refine`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: b,
  });

  const data = await response.json();
  await prisma.runSampling.create({
    data: {
      datasetId: miningRun.datasetId,
      k,
      strategy,
      result: data["patterns"],
      status: RunSamplingStatus.SUCCESS,
    },
  });
  
  if (!response.ok) {
    await prisma.runSampling.create({
      data: {
        datasetId: miningRun.datasetId,
        k,
        strategy,
        status: RunSamplingStatus.FAILED,
      },
    });
    console.error("FastAPI Error Response:", JSON.stringify(data, null, 2));
  }

  return NextResponse.json(data, { status: response.status });
}
