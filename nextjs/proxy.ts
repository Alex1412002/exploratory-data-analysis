// proxy.ts
import { NextRequest } from "next/server";
import nextAuthMiddleware from "next-auth/middleware";

// On wrappe la middleware de NextAuth dans une vraie fonction "proxy"
export default function proxy(request: NextRequest) {
	// @ts-expect-error next-auth middleware signature
	return nextAuthMiddleware(request);
}

// Les routes à protéger :
export const config = {
	matcher: [
		// tout sauf /api, assets, publics, auth, etc.
		"/((?!api|auth|_next/static|_next/image|favicon.ico|robots.txt|sitemap.xml|.*\\.(?:png|jpg|jpeg|gif|svg|webp|ico|css|js|map|txt)).*)",
	],
};
