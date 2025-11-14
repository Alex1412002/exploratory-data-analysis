// app/auth/signin/page.tsx
"use client";

import { useState } from "react";
import { signIn } from "next-auth/react";
import { useSearchParams } from "next/navigation";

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
			{/* Formulaire */}
			<img
				src="/logo2.png"
				alt="Logo"
				className="mx-auto my-6"
				style={{ width: "60%" }}
			/>
			<div className="text-3xl font-semibold w-full text-center">
				Pattern Minator
			</div>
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
						className="w-full rounded-lg bg-slate-100/5 border border-slate-100/20 px-3 py-2 outline-none focus:ring-2 focus:ring-slate-100/30"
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
						className="w-full rounded-lg bg-slate-100/5 border border-slate-100/20 px-3 py-2 outline-none focus:ring-2 focus:ring-slate-100/30"
						placeholder="••••••••"
						value={password}
						onChange={(e) => setPassword(e.target.value)}
					/>
				</div>

				<button
					className="w-full px-3 py-2 rounded-lg bg-slate-100/10 text-slate-100 font-medium hover:opacity-90 active:opacity-90"
					type="submit"
				>
					Se connecter
				</button>

				{/* Lien "Créer un compte" */}
				<p className="text-center text-sm text-muted-foreground">
					Pas encore de compte ?{" "}
					<a
						href="/auth/register"
						className="font-medium text-slate-100 hover:underline"
					>
						Créer un compte
					</a>
				</p>
			</form>
		</main>
	);
}
