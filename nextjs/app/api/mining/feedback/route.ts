import { NextResponse } from "next/server";
import { getServerSession } from "next-auth";
import { authOptions } from "../../auth/auth-options";
import { prisma } from "@/prisma/client";

export async function POST(req: Request) {
  const session = await getServerSession(authOptions);
  if (!session?.user?.id) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { datasetId, feedback } = await req.json();

  if (!datasetId) {
    return NextResponse.json(
      { error: "datasetId query param is required" },
      { status: 400 }
    );
  }

  const currentFeedback = await prisma.feedback.findFirst({
    where: {
      datasetId,
    },
  });

  if (!currentFeedback) {
    await prisma.feedback.create({
      data: {
        datasetId,
        feedback,
      },
    });
  } else {
    await prisma.feedback.update({
      where: {
        id: currentFeedback.id,
      },
      data: {
        feedback
      },
    });
  }

  return NextResponse.json({ status: 200 });
}
