import type { NextAuthOptions } from "next-auth";
import CredentialsProvider from "next-auth/providers/credentials";
import { PrismaAdapter } from "@next-auth/prisma-adapter";
import bcrypt from "bcryptjs";
import { prisma } from "@/prisma/client";

export const authOptions: NextAuthOptions = {
	adapter: PrismaAdapter(prisma),
	session: { strategy: "jwt" },
	providers: [
		CredentialsProvider({
			name: "Email & mot de passe",
			credentials: {
				email: { label: "Email", type: "email" },
				password: { label: "Mot de passe", type: "password" },
			},
			async authorize(credentials) {
				if (!credentials?.email || !credentials.password) return null;

				const user = await prisma.user.findUnique({
					where: { email: credentials.email },
					include: { userServices: true },
				});
				if (!user || !user.userServices || !user.userServices.passwordHash) return null;

				const ok = await bcrypt.compare(
					credentials.password,
					user.userServices.passwordHash
				);
				if (!ok) return null;
				return {
					id: user.id,
					name: user.name,
					email: user.email,
				};
			},
		}),
	],
	callbacks: {
		async jwt({ token, user, account }) {
			if (user) {
				token.id = (user as any).id;
			}
			// si login OAuth, tu peux stocker provider
			if (account) token.provider = account.provider;
			return token;
		},
		async session({ session, token }) {
			if (session.user) {
				(session.user as any).id = token.id;
			}
			return session;
		},
	},
	pages: {
		signIn: "/auth/signin", // page custom ci-dessous
	},
};
