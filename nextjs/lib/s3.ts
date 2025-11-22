// lib/s3.ts
import {
	S3Client,
	PutObjectCommand,
	CreateBucketCommand,
	HeadBucketCommand,
	DeleteObjectCommand,
	ListObjectsV2Command,
	ListObjectsV2CommandOutput,
	DeleteObjectsCommand,
} from "@aws-sdk/client-s3";

const endpoint = process.env.S3_ENDPOINT!;
const region = process.env.S3_REGION ?? "us-east-1";
const accessKeyId = process.env.S3_ACCESS_KEY!;
const secretAccessKey = process.env.S3_SECRET_KEY!;
const bucket = process.env.S3_BUCKET!;

export const s3Client = new S3Client({
	region,
	endpoint,
	forcePathStyle: true, // important pour MinIO
	credentials: {
		accessKeyId,
		secretAccessKey,
	},
});

async function ensureBucketExists() {
	try {
		await s3Client.send(
			new HeadBucketCommand({
				Bucket: bucket,
			})
		);
		// il existe, on ne fait rien
	} catch (err) {
		// il n’existe pas → on le crée
		await s3Client.send(
			new CreateBucketCommand({
				Bucket: bucket,
			})
		);
	}
}

export async function uploadToS3(params: {
	key: string;
	body: Buffer | string;
	contentType?: string;
}) {
	// s’assurer que le bucket existe
	await ensureBucketExists();

	const command = new PutObjectCommand({
		Bucket: bucket,
		Key: params.key,
		Body: params.body,
		ContentType: params.contentType ?? "text/plain",
	});

	await s3Client.send(command);

	return `${bucket}/${params.key}`;
}

export async function deleteFromS3(key: string) {
	const command = new DeleteObjectCommand({
		Bucket: bucket,
		Key: key,
	});
	await s3Client.send(command);
}

export async function deletePrefixFromS3(prefix: string) {
	let continuationToken: string | undefined = undefined;

	do {
		const listed: ListObjectsV2CommandOutput = await s3Client.send(
			new ListObjectsV2Command({
				Bucket: bucket,
				Prefix: prefix,
				ContinuationToken: continuationToken,
			})
		);

		const contents = listed.Contents ?? [];
		if (contents.length === 0) break;

		const objectsToDelete = contents
			.filter((item) => !!item.Key)
			.map((item) => ({ Key: item.Key! }));

		await s3Client.send(
			new DeleteObjectsCommand({
				Bucket: bucket,
				Delete: {
					Objects: objectsToDelete,
				},
			})
		);

		if (listed.IsTruncated && listed.NextContinuationToken) {
			continuationToken = listed.NextContinuationToken;
		} else {
			continuationToken = undefined;
		}
	} while (continuationToken);
}
