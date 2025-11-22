// app/api/auth/register/route.ts
import { NextResponse } from "next/server";
import bcrypt from "bcryptjs";
import { prisma } from "@/prisma/client";

export async function POST(req: Request) {
	try {
		const { name, email, password } = (await req.json()) as {
			name?: string;
			email?: string;
			password?: string;
		};

		if (!name || !email || !password) {
			return NextResponse.json(
				{ message: "Champs manquants." },
				{ status: 400 }
			);
		}
		if (password.length < 8) {
			return NextResponse.json(
				{ message: "Mot de passe trop court." },
				{ status: 400 }
			);
		}

		const existing = await prisma.user.findUnique({ where: { email } });
		if (existing) {
			return NextResponse.json(
				{ message: "Un compte avec cet email existe déjà." },
				{ status: 409 }
			);
		}

		const passwordHash = await bcrypt.hash(password, 10);

		await prisma.user.create({
			data: {
				name,
				email,
				userServices: {
					create: {
						passwordHash,
					}
				}
			},
		});

		return NextResponse.json({ ok: true }, { status: 201 });
	} catch (e) {
		console.error("[REGISTER] error:", e);
		return NextResponse.json({ message: "Erreur serveur." }, { status: 500 });
	}
}
