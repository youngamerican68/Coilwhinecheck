/**
 * Home page with audio upload and analysis trigger.
 */
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { AudioUpload } from '../components/AudioUpload';
import { analyzeAudio } from '../services/api';
import styles from './Home.module.css';

export function Home() {
  const navigate = useNavigate();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [userNotes, setUserNotes] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileSelect = (file: File) => {
    setSelectedFile(file);
    setError(null);
  };

  const handleAnalyze = async () => {
    if (!selectedFile) {
      setError('Please select an audio file first');
      return;
    }

    setIsAnalyzing(true);
    setError(null);

    try {
      const result = await analyzeAudio(selectedFile, userNotes || undefined);
      // Navigate to report page
      navigate(`/report/${result.report_id}`);
    } catch (err: any) {
      console.error('Analysis failed:', err);
      setError(
        err.response?.data?.detail ||
        err.message ||
        'Analysis failed. Please try again.'
      );
      setIsAnalyzing(false);
    }
  };

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <h1 className={styles.title}>AI Soundcheck for Your GPU</h1>
        <p className={styles.subtitle}>
          Upload or record your GPU noise to get instant analysis and peace of mind
        </p>
      </header>

      <main className={styles.main}>
        <section className={styles.features}>
          <div className={styles.feature}>
            <div className={styles.featureIcon}>🎵</div>
            <h3>Audio Analysis</h3>
            <p>Advanced DSP identifies coil whine, fan issues, and other GPU sounds</p>
          </div>
          <div className={styles.feature}>
            <div className={styles.featureIcon}>🤖</div>
            <h3>AI Diagnosis</h3>
            <p>Get plain-language explanations and risk assessments</p>
          </div>
          <div className={styles.feature}>
            <div className={styles.featureIcon}>📄</div>
            <h3>Warranty Reports</h3>
            <p>Download formatted reports for RMA and support tickets</p>
          </div>
        </section>

        <section className={styles.uploadSection}>
          <h2 className={styles.sectionTitle}>Upload Your GPU Audio</h2>

          <AudioUpload
            onFileSelect={handleFileSelect}
            disabled={isAnalyzing}
          />

          {selectedFile && !isAnalyzing && (
            <div className={styles.selectedFile}>
              <svg className={styles.fileIcon} viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
              </svg>
              <span className={styles.fileName}>{selectedFile.name}</span>
              <span className={styles.fileSize}>
                ({(selectedFile.size / 1024 / 1024).toFixed(2)} MB)
              </span>
            </div>
          )}

          <div className={styles.notesSection}>
            <label htmlFor="userNotes" className={styles.label}>
              Context (Optional)
            </label>
            <textarea
              id="userNotes"
              className={styles.textarea}
              placeholder="E.g., Running Qwen3-VL-30B in LM Studio on RTX 4090, fans at 80%..."
              value={userNotes}
              onChange={(e) => setUserNotes(e.target.value)}
              disabled={isAnalyzing}
              rows={3}
            />
            <p className={styles.hint}>
              Provide details about your GPU model, workload, and any other relevant context
            </p>
          </div>

          <button
            className={styles.analyzeButton}
            onClick={handleAnalyze}
            disabled={!selectedFile || isAnalyzing}
          >
            {isAnalyzing ? (
              <>
                <span className={styles.spinner}></span>
                Analyzing...
              </>
            ) : (
              'Analyze Audio'
            )}
          </button>

          {error && (
            <div className={styles.error}>
              <svg className={styles.errorIcon} viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              {error}
            </div>
          )}
        </section>

        <section className={styles.disclaimer}>
          <p>
            <strong>Disclaimer:</strong> This tool provides informational analysis only and is not a
            hardware diagnostic or safety guarantee. Always consult your GPU manufacturer or a
            professional technician for definitive assessment.
          </p>
        </section>
      </main>
    </div>
  );
}
