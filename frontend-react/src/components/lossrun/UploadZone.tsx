import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, AlertCircle, Loader2 } from 'lucide-react';

interface Props {
  onUpload: (file: File) => void;
  status: 'idle' | 'uploading' | 'processing' | 'ready' | 'error';
  error: string | null;
}

const UploadZone: React.FC<Props> = ({ onUpload, status, error }) => {
  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      onUpload(acceptedFiles[0]);
    }
  }, [onUpload]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    multiple: false,
    disabled: status !== 'idle' && status !== 'error'
  });

  if (status === 'uploading' || status === 'processing') {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '4rem' }}>
        <Loader2 size={48} className="animate-spin" style={{ color: 'var(--primary)', marginBottom: '1.5rem' }} />
        <h3 style={{ margin: 0 }}>{status === 'uploading' ? 'Uploading Document...' : 'Processing Analysis...'}</h3>
        <p style={{ color: 'var(--text-muted)' }}>This may take a few moments. We are extracting historical terms.</p>
      </div>
    );
  }

  return (
    <div className="upload-section" {...getRootProps()}>
      <input {...getInputProps()} />
      <Upload size={48} className="upload-icon" />
      <div>
        <h3 style={{ fontSize: '1.25rem', marginBottom: '0.5rem' }}>
          {isDragActive ? 'Drop the PDF here' : 'Upload Lossrun PDF'}
        </h3>
        <p style={{ color: 'var(--text-muted)' }}>Drag and drop your PDF here, or click to browse files</p>
      </div>
      {error && (
        <div style={{ 
          marginTop: '1.5rem', 
          color: 'var(--error)', 
          background: '#fef2f2', 
          padding: '0.75rem', 
          borderRadius: '8px',
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.5rem',
          fontSize: '0.9rem',
          fontWeight: 500
        }}>
          <AlertCircle size={16} /> {error}
        </div>
      )}
    </div>
  );
};

export default UploadZone;
