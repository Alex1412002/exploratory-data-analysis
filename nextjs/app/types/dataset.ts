import { PreprocessingStatus } from "@/lib/generated/prisma/enums";

export type DatasetHeader = {
	type: "header";
	id: string;
	name: string;
	createdAt?: string;
	extension: string;
	size: number;
	headerLine: boolean | null;
	data_type: "transactionnel" | "sequentiel" | null;
	columns: string[] | null;
	separator: string | null;
	usefulColumns: number[];
	preprocessing: PreprocessingStatus;
	s3Key: string;
	isPPsettedup: boolean;
	min_length: number;
	remove_duplicates: boolean;
	remove_missing: boolean;
	normalize_names: boolean;
	group_by_columns: string;
	item_column: string;
	order_by_column: string;
	max_sequence_length: number;
	file_type: "csv" | "spmf";
	hasMiningRun: boolean;
};

export type PreprocessingSettings = {
	min_length: number;
	remove_duplicates: boolean;
	remove_missing: boolean;
	normalize_names: boolean;
	group_by_columns: string;
	item_column: string;
	order_by_column: string;
	max_sequence_length: number;
};

export type DatasetData = {
	type: "data";
	id: string;
	name: string;
	content: string;
	extension: string;
	size: string;
};
