"use client";
import { signIn, signOut } from "next-auth/react";

export function GoogleButton() {
	return (
		<button
			onClick={() => signIn("google", { callbackUrl: "/" })}
			className="px-3 py-2 rounded bg-slate-100/10 text-slate-100 hover:bg-slate-100/20"
		>
			Continue with Google
		</button>
	);
}

export function SignOutButton() {
	return (
		<button onClick={() => signOut()} className="px-3 py-2 rounded border">
			Sign out
		</button>
	);
}
