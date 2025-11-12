"use client";
import { signIn, signOut } from "next-auth/react";

export function GoogleButton() {
	return (
		<button
			onClick={() => signIn("google", { callbackUrl: "/" })}
			className="px-3 py-2 rounded bg-primary text-primary-foreground"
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
