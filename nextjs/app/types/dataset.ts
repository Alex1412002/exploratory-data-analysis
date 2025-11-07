export type DatasetHeader = {
	type: "header";
	id: number;
	name: string;
	uploaded_at?: string;
	extension: string;
	size: string;
	header_line: boolean | null;
	data_type: "transactionnel" | null;
	columns: string[] | null;
	separator: string | null;
	useful_columns: number[];
};

export type DatasetData = {
	type: "data";
	id: number;
	name: string;
	content: string;
	extension: string;
	size: string;
};
