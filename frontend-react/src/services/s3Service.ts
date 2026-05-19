import { S3Client, PutObjectCommand, GetObjectCommand } from '@aws-sdk/client-s3';
import type { LossRunData } from '../types';

const accessKeyId = import.meta.env.VITE_AWS_ACCESS_KEY_ID;
const secretAccessKey = import.meta.env.VITE_AWS_SECRET_ACCESS_KEY;
const region = import.meta.env.VITE_AWS_REGION || 'us-east-1';
const bucketName = import.meta.env.VITE_AWS_S3_BUCKET;
const sessionToken = import.meta.env.VITE_AWS_SESSION_TOKEN;

const client = (accessKeyId && secretAccessKey) ? new S3Client({
  region,
  credentials: {
    accessKeyId,
    secretAccessKey,
    sessionToken,
  },
}) : null;

export const uploadPDF = async (file: File, submissionId: string) => {
  if (!client || !bucketName) throw new Error("AWS credentials or Bucket Name not configured in .env");

  const command = new PutObjectCommand({
    Bucket: bucketName,
    Key: `input/${submissionId}/${file.name}`,
    Body: file,
    ContentType: 'application/pdf'
  });

  return await client.send(command);
};

export const fetchJSON = async (
  fileName: string,
  submissionId: string,
): Promise<LossRunData> => {
  if (!client || !bucketName) throw new Error("AWS credentials or Bucket Name not configured in .env");

  const jsonName = fileName.replace('.pdf', '.json');
  const key = `output/${submissionId}/${jsonName}`;
  const command = new GetObjectCommand({
    Bucket: bucketName,
    Key: key
  });

  const response = await client.send(command);
  const bodyContents = await response.Body?.transformToString();
  
  if (!bodyContents) throw new Error("Empty response from S3");
  return JSON.parse(bodyContents) as LossRunData;
};

export const isConfigured = () => {
  return !!(accessKeyId && secretAccessKey && bucketName);
};
