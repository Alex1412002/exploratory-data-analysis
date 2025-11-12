import { PreprocessingStatus } from "@/lib/generated/prisma/enums";

export type DatasetHeader = {
	type: "header";
	id: string;
	name: string;
	createdAt?: string;
	extension: string;
	size: string;
	headerLine: boolean | null;
	data_type: "transactionnel" | "sequenciel" | null;
	columns: string[] | null;
	separator: string | null;
	usefulColumns: number[];
	preprocessing: PreprocessingStatus;
};

export type DatasetData = {
	type: "data";
	id: string;
	name: string;
	content: string;
	extension: string;
	size: string;
};
