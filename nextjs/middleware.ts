export { default } from "next-auth/middleware";

export const config = {
	matcher: [
		// tout sauf /api, assets, fichiers publics ET les routes /auth/*
		"/((?!api|auth|_next/static|_next/image|favicon.ico|robots.txt|sitemap.xml|.*\\.(?:png|jpg|jpeg|gif|svg|webp|ico|css|js|map|txt)).*)",
	],
};
