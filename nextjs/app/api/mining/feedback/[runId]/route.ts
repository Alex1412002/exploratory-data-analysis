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

  const feedback = await prisma.feedback.findFirst({
    where: { datasetId: runId },
  });

  if (!feedback) {
    return NextResponse.json([], { status: 200 });
  }

  return NextResponse.json(feedback.feedback, { status: 200 });
}
