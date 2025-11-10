// app/auth/signin/page.tsx
"use client";

import { useState } from "react";
import { signIn } from "next-auth/react";
import { useSearchParams } from "next/navigation";
import Image from "next/image";

export default function LoginPage() {
	const [email, setEmail] = useState("");
	const [password, setPassword] = useState("");
	const sp = useSearchParams();

	let callbackUrl = sp.get("callbackUrl") ?? "/";
	if (callbackUrl.startsWith("/auth")) callbackUrl = "/";

	const onSubmit = async (e: React.FormEvent) => {
		e.preventDefault();
		await signIn("credentials", { email, password, callbackUrl });
	};

	return (
		<main className="mx-auto max-w-sm p-8 space-y-8">
			{/* Gros titre */}
			<h1 className="text-5xl md:text-6xl font-extrabold tracking-tight text-center">
				<span className="bg-gradient-to-r from-blue-900 via-gray-700 to-gray-900 bg-clip-text text-transparent">
					LateX Online
				</span>
			</h1>

			{/* Formulaire */}
			<form onSubmit={onSubmit} className="space-y-3">
				<div className="space-y-1.5">
					<label htmlFor="email" className="text-sm font-medium">
						Email
					</label>
					<input
						id="email"
						type="email"
						autoComplete="email"
						required
						className="w-full rounded-lg border px-3 py-2 outline-none focus:ring-2 focus:ring-primary/30"
						placeholder="email@exemple.com"
						value={email}
						onChange={(e) => setEmail(e.target.value)}
					/>
				</div>

				<div className="space-y-1.5">
					<label htmlFor="password" className="text-sm font-medium">
						Mot de passe
					</label>
					<input
						id="password"
						type="password"
						autoComplete="current-password"
						required
						className="w-full rounded-lg border px-3 py-2 outline-none focus:ring-2 focus:ring-primary/30"
						placeholder="••••••••"
						value={password}
						onChange={(e) => setPassword(e.target.value)}
					/>
				</div>

				<button
					className="w-full px-3 py-2 rounded-lg bg-primary text-primary-foreground font-medium hover:opacity-95 active:opacity-90"
					type="submit"
				>
					Se connecter
				</button>

				{/* Lien "Créer un compte" */}
				<p className="text-center text-sm text-muted-foreground">
					Pas encore de compte ?{" "}
					<a
						href="/auth/register"
						className="font-medium text-primary hover:underline"
					>
						Créer un compte
					</a>
				</p>
			</form>

			{/* séparateur */}
			<div className="relative">
				<div className="absolute inset-0 flex items-center">
					<span className="w-full border-t" />
				</div>
				<div className="relative flex justify-center text-xs uppercase">
					<span className="bg-background px-2 text-muted-foreground">ou</span>
				</div>
			</div>
		</main>
	);
}
