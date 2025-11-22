// lib/pretty-fetch.ts

type FetchOptions = {
	method?: string;
	headers?: Record<string, string>;
	body?: any;
};

export async function prettyFetch<T = any>(
	url: string,
	options: FetchOptions = {}
): Promise<T> {
	const method = options.method ?? "GET";
	const body = options.body ?? undefined;
	// Prépare le log coloré
	const colorMethod =
		method === "GET"
			? "color: #61dafb"
			: method === "POST"
			? "color: #4ade80"
			: method === "PUT"
			? "color: #facc15"
			: method === "DELETE"
			? "color: #f87171"
			: "color: #cbd5e1";

	const res = await fetch(url, {
		...options,
		headers: {
			"Content-Type": "application/json",
			...(options.headers ?? {}),
		},
		body: body ? JSON.stringify(body) : undefined,
	});

	const contentType = res.headers.get("content-type");
	const result =
		contentType && contentType.includes("application/json")
			? await res.json().catch(() => null)
			: await res.text().catch(() => null);

	// Log du résultat en couleur selon le statut
	const statusColor = res.ok ? "color: #4ade80" : "color: #f87171";
	console.log(
		`%c${method}%c ${url}\n%cBody:`,
		colorMethod,
		"color: inherit",
		"color: #a3e635",
		body
	);
	console.log(
		`%cResponse:`,
		statusColor,
		typeof result === "string" ? result : JSON.stringify(result, null, 2)
	);

	if (!res.ok) {
		throw new Error(`Request failed: ${res.status} ${res.statusText}`);
	}

	return result as T;
}
