import { useState } from 'react';
import { uploadPDF, fetchJSON } from '../services/s3Service';
import type { LossRunData } from '../types';

const buildSubmissionId = (file: File) => {
  const sanitizedName = file.name.replace(/[^a-zA-Z0-9._-]/g, '_');

  return `sub_${sanitizedName}_${file.size}_${file.lastModified}`;
};

export const useLossRun = () => {
  const [status, setStatus] = useState<'idle' | 'uploading' | 'processing' | 'ready' | 'error'>('idle');
  const [data, setData] = useState<LossRunData | null>(null);
  const [error, setError] = useState<string | null>(null);

  const processFile = async (file: File) => {
    setStatus('uploading');
    setError(null);

    const submissionId = buildSubmissionId(file);

    try {
      await uploadPDF(file, submissionId);
      setStatus('processing');
      
      // Poll for result
      await pollForResult(file.name, submissionId);
    } catch (caughtError) {
      console.error(caughtError);
      const message = caughtError instanceof Error
        ? caughtError.message
        : "Failed to process file";

      setError(message);
      setStatus('error');
    }
  };

  const pollForResult = async (fileName: string, submissionId: string, retries = 30) => {
    for (let i = 0; i < retries; i++) {
      try {
        const result = await fetchJSON(fileName, submissionId);
        setData(result);
        setStatus('ready');
        return;
      } catch {
        // Wait 2 seconds before next retry
        await new Promise(resolve => setTimeout(resolve, 2000));
      }
    }
    setError("Processing timed out. Please check your S3 bucket.");
    setStatus('error');
  };

  const reset = () => {
    setStatus('idle');
    setData(null);
    setError(null);
  };

  return { status, data, error, processFile, reset };
};
