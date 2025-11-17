/**
 * Audio file upload component with drag-and-drop support.
 */
import React, { useState, useRef } from 'react';
import styles from './AudioUpload.module.css';

interface AudioUploadProps {
  onFileSelect: (file: File) => void;
  disabled?: boolean;
}

const ALLOWED_TYPES = ['audio/wav', 'audio/mpeg', 'audio/mp3', 'audio/ogg', 'audio/x-m4a', 'audio/flac'];
const MAX_SIZE_MB = 50;

export function AudioUpload({ onFileSelect, disabled = false }: AudioUploadProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const validateFile = (file: File): string | null => {
    // Check file type
    const extension = file.name.split('.').pop()?.toLowerCase();
    const validExtensions = ['wav', 'mp3', 'ogg', 'm4a', 'flac'];

    if (!validExtensions.includes(extension || '')) {
      return `Invalid file type. Please upload: ${validExtensions.join(', ')}`;
    }

    // Check file size
    const sizeMB = file.size / (1024 * 1024);
    if (sizeMB > MAX_SIZE_MB) {
      return `File too large (${sizeMB.toFixed(1)} MB). Maximum size: ${MAX_SIZE_MB} MB`;
    }

    return null;
  };

  const handleFile = (file: File) => {
    const validationError = validateFile(file);
    if (validationError) {
      setError(validationError);
      return;
    }

    setError(null);
    onFileSelect(file);
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      handleFile(file);
    }
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    if (!disabled) {
      setIsDragging(true);
    }
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    if (disabled) return;

    const file = e.dataTransfer.files[0];
    if (file) {
      handleFile(file);
    }
  };

  const handleClick = () => {
    if (!disabled) {
      fileInputRef.current?.click();
    }
  };

  return (
    <div className={styles.container}>
      <div
        className={`${styles.uploadBox} ${isDragging ? styles.dragging : ''} ${disabled ? styles.disabled : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={handleClick}
      >
        <input
          ref={fileInputRef}
          type="file"
          accept=".wav,.mp3,.ogg,.m4a,.flac"
          onChange={handleFileInput}
          disabled={disabled}
          className={styles.hiddenInput}
        />

        <div className={styles.uploadContent}>
          <svg className={styles.uploadIcon} viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
          </svg>

          <p className={styles.uploadText}>
            {disabled ? 'Processing...' : 'Drop your audio file here or click to browse'}
          </p>
          <p className={styles.uploadHint}>
            Supported: WAV, MP3, OGG, M4A, FLAC (max {MAX_SIZE_MB} MB)
          </p>
        </div>
      </div>

      {error && (
        <div className={styles.error}>
          <svg className={styles.errorIcon} viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          {error}
        </div>
      )}

      {/* TODO: Browser recording feature - uncomment when ready to implement
      <div className={styles.recordingSection}>
        <button className={styles.recordButton} disabled>
          <svg className={styles.recordIcon} viewBox="0 0 24 24" fill="currentColor">
            <circle cx="12" cy="12" r="10" />
          </svg>
          Record in Browser (Coming Soon)
        </button>
      </div>
      */}
    </div>
  );
}
