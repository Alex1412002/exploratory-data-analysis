export type DatasetHeader = {
	type: "header";
	id: string;
	name: string;
	createdAt?: string;
	extension: string;
	size: string;
	headerLine: boolean | null;
	data_type: "transactionnel" | null;
	columns: string[] | null;
	separator: string | null;
	usefulColumns: number[];
};

export type DatasetData = {
	type: "data";
	id: string;
	name: string;
	content: string;
	extension: string;
	size: string;
};
