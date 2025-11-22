import { NextResponse } from "next/server";
import { getServerSession } from "next-auth";
import { authOptions } from "../../../auth/auth-options";
import { prisma } from "@/prisma/client";

export async function GET(
  _req: Request,
  { params }: { params: Promise<{ runId: string }> }
) {
  const session = await getServerSession(authOptions);
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { runId } = await params;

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

  if (!run) {
    return NextResponse.json({ error: "Run not found" }, { status: 404 });
  }

  return NextResponse.json(run, { status: 200 });
}
