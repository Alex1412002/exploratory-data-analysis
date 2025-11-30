import { NextResponse } from "next/server";
import { getServerSession } from "next-auth";
import { authOptions } from "../../auth/auth-options";
import { prisma } from "@/prisma/client";

export async function GET(req: Request) {
  const session = await getServerSession(authOptions);
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { searchParams } = new URL(req.url);
  const datasetId = searchParams.get("datasetId");

  if (!datasetId) {
    return NextResponse.json(
      { error: "datasetId query param is required" },
      { status: 400 }
    );
  }

  const runs = await prisma.runSampling.findMany({
    where: {
      datasetId,
      dataset: { ownerId: session.user.id },
    },
    select: {
      id: true,
      datasetId: true,
      strategy: true,
      k: true,
      status: true,
      createdAt: true,
      updatedAt: true,
      result: false,
    },
    orderBy: { createdAt: "desc" },
  });

  return NextResponse.json(runs, { status: 200 });
}
