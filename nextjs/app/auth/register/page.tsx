// app/auth/register/page.tsx
"use client";

import { useState } from "react";
import { useSearchParams } from "next/navigation";
import { signIn } from "next-auth/react";

export default function RegisterPage() {
	const [name, setName] = useState("");
	const [email, setEmail] = useState("");
	const [password, setPassword] = useState("");
	const [checkPassword, setCheckPassword] = useState("");
	const [loading, setLoading] = useState(false);
	const [err, setErr] = useState<string | null>(null);

	const sp = useSearchParams();

	let callbackUrl = sp.get("callbackUrl") ?? "/";
	if (callbackUrl.startsWith("/auth")) callbackUrl = "/";

	const onSubmit = async (e: React.FormEvent) => {
		e.preventDefault();
		setErr(null);

		if (!name.trim()) return setErr("Le nom est requis.");
		if (!email.trim()) return setErr("L’email est requis.");
		if (password.length < 8)
			return setErr("Le mot de passe doit contenir au moins 8 caractères.");
		if (password !== checkPassword)
			return setErr("Les mots de passe ne correspondent pas.");

		setLoading(true);
		try {
			const res = await fetch("/api/auth/register", {
				method: "POST",
				headers: { "Content-Type": "application/json" },
				body: JSON.stringify({
					name: name.trim(),
					email: email.trim(),
					password,
				}),
			});

			if (res.ok) {
				// auto-login
				const sign = await signIn("credentials", {
					email,
					password,
					callbackUrl,
				});
				if (!sign?.ok && sign?.error)
					setErr("Inscription OK, mais connexion impossible.");
			} else {
				const data = await res.json().catch(() => ({} as any));
				setErr(data?.message ?? "Impossible de créer le compte.");
			}
		} catch (e) {
			setErr("Erreur réseau.");
		} finally {
			setLoading(false);
		}
	};

	return (
		<main className="mx-auto max-w-sm p-8 space-y-6">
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
					<label htmlFor="name" className="text-sm font-medium">
						Nom
					</label>
					<input
						id="name"
						type="text"
						autoComplete="name"
						required
						className="w-full rounded-lg bg-slate-100/5 border border-slate-100/20 px-3 py-2 outline-none focus:ring-2 focus:ring-slate-100/30"
						placeholder="Votre nom"
						value={name}
						onChange={(e) => setName(e.target.value)}
					/>
				</div>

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
						autoComplete="new-password"
						required
						className="w-full rounded-lg bg-slate-100/5 border border-slate-100/20 px-3 py-2 outline-none focus:ring-2 focus:ring-slate-100/30"
						placeholder="••••••••"
						value={password}
						onChange={(e) => setPassword(e.target.value)}
					/>
					<p className="text-xs text-muted-foreground">
						Au moins 8 caractères.
					</p>
				</div>

				<div className="space-y-1.5">
					<label htmlFor="check" className="text-sm font-medium">
						Confirmer le mot de passe
					</label>
					<input
						id="check"
						type="password"
						autoComplete="new-password"
						required
						className="w-full rounded-lg bg-slate-100/5 border border-slate-100/20 px-3 py-2 outline-none focus:ring-2 focus:ring-slate-100/30"
						placeholder="••••••••"
						value={checkPassword}
						onChange={(e) => setCheckPassword(e.target.value)}
					/>
				</div>

				{err && <p className="text-sm text-red-600">{err}</p>}

				<button
					disabled={loading}
					className="w-full px-3 py-2 rounded-lg bg-slate-100/10 text-slate-100 font-medium hover:opacity-90 active:opacity-90 disabled:opacity-60"
					type="submit"
				>
					{loading ? "Création en cours…" : "Créer un compte"}
				</button>

				<p className="text-center text-sm text-muted-foreground">
					Déjà inscrit ?{" "}
					<a
						href="/auth/signin"
						className="font-medium text-slate-100 hover:underline"
					>
						Se connecter
					</a>
				</p>
			</form>
		</main>
	);
}
