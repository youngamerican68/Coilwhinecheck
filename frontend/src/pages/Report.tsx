/**
 * Report display page showing analysis results.
 */
import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { RiskBadge } from '../components/RiskBadge';
import { getReport, getPdfDownloadUrl } from '../services/api';
import { ReportResponse } from '../types';
import styles from './Report.module.css';

export function Report() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [report, setReport] = useState<ReportResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!id) {
      setError('No report ID provided');
      setLoading(false);
      return;
    }

    const fetchReport = async () => {
      try {
        const data = await getReport(id);
        setReport(data);
      } catch (err: any) {
        console.error('Failed to fetch report:', err);
        setError(err.response?.data?.detail || 'Failed to load report');
      } finally {
        setLoading(false);
      }
    };

    fetchReport();
  }, [id]);

  const handleCopyWarrantyText = async () => {
    if (!report) return;

    try {
      await navigator.clipboard.writeText(report.warranty_report_text);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (err) {
      console.error('Failed to copy:', err);
    }
  };

  const handleDownloadPdf = () => {
    if (!id) return;
    window.open(getPdfDownloadUrl(id), '_blank');
  };

  if (loading) {
    return (
      <div className={styles.container}>
        <div className={styles.loading}>
          <div className={styles.spinner}></div>
          <p>Loading report...</p>
        </div>
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className={styles.container}>
        <div className={styles.errorContainer}>
          <h2>Error</h2>
          <p>{error || 'Report not found'}</p>
          <button onClick={() => navigate('/')} className={styles.homeButton}>
            Return Home
          </button>
        </div>
      </div>
    );
  }

  const confidencePercentage = Math.round(report.confidence * 100);
  const reportDate = new Date(report.created_at).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <button onClick={() => navigate('/')} className={styles.backButton}>
          ← Back to Home
        </button>
        <h1 className={styles.title}>GPU Soundcheck Report</h1>
        <p className={styles.subtitle}>Generated on {reportDate}</p>
      </header>

      <main className={styles.main}>
        {/* Summary Section */}
        <section className={styles.summaryCard}>
          <div className={styles.summaryHeader}>
            <RiskBadge riskLevel={report.risk_level} />
            <div className={styles.confidence}>
              <div className={styles.confidenceLabel}>Confidence</div>
              <div className={styles.confidenceValue}>{confidencePercentage}%</div>
              <div className={styles.confidenceBar}>
                <div
                  className={styles.confidenceFill}
                  style={{ width: `${confidencePercentage}%` }}
                ></div>
              </div>
            </div>
          </div>

          <div className={styles.diagnosis}>
            <h2>Diagnosis</h2>
            <p className={styles.diagnosisText}>{report.diagnosis_summary}</p>
          </div>
        </section>

        {/* Detailed Explanation */}
        <section className={styles.card}>
          <h2 className={styles.cardTitle}>Detailed Explanation</h2>
          <p className={styles.cardText}>{report.detailed_explanation}</p>
        </section>

        {/* User Context */}
        {report.user_notes && (
          <section className={styles.card}>
            <h2 className={styles.cardTitle}>Your Context</h2>
            <p className={styles.cardText}>{report.user_notes}</p>
          </section>
        )}

        {/* Warranty Report */}
        <section className={styles.card}>
          <div className={styles.cardHeader}>
            <h2 className={styles.cardTitle}>Warranty/Support Report</h2>
            <button
              onClick={handleCopyWarrantyText}
              className={styles.copyButton}
            >
              {copied ? (
                <>
                  <svg className={styles.buttonIcon} viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  Copied!
                </>
              ) : (
                <>
                  <svg className={styles.buttonIcon} viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 5H6a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2v-1M8 5a2 2 0 002 2h2a2 2 0 002-2M8 5a2 2 0 012-2h2a2 2 0 012 2m0 0h2a2 2 0 012 2v3m2 4H10m0 0l3-3m-3 3l3 3" />
                  </svg>
                  Copy Text
                </>
              )}
            </button>
          </div>
          <div className={styles.warrantyBox}>
            <p className={styles.warrantyText}>{report.warranty_report_text}</p>
          </div>
          <p className={styles.hint}>
            Copy this text for use in support tickets or warranty claims
          </p>
        </section>

        {/* Technical Details */}
        <section className={styles.card}>
          <h2 className={styles.cardTitle}>Technical Audio Analysis</h2>
          <div className={styles.technicalGrid}>
            <div className={styles.metric}>
              <div className={styles.metricLabel}>Duration</div>
              <div className={styles.metricValue}>
                {report.features.duration_seconds.toFixed(1)}s
              </div>
            </div>
            <div className={styles.metric}>
              <div className={styles.metricLabel}>Average Loudness</div>
              <div className={styles.metricValue}>
                {report.features.avg_loudness_db.toFixed(1)} dBFS
              </div>
            </div>
            <div className={styles.metric}>
              <div className={styles.metricLabel}>Dominant Frequency</div>
              <div className={styles.metricValue}>
                {report.features.spectral_profile.dominant_frequency_hz.toFixed(0)} Hz
              </div>
            </div>
            <div className={styles.metric}>
              <div className={styles.metricLabel}>Narrowband Tone</div>
              <div className={styles.metricValue}>
                {(report.features.spectral_profile.narrowband_tone_likelihood * 100).toFixed(0)}%
              </div>
            </div>
            <div className={styles.metric}>
              <div className={styles.metricLabel}>Low Freq Energy</div>
              <div className={styles.metricValue}>
                {(report.features.spectral_profile.low_band_energy * 100).toFixed(1)}%
              </div>
            </div>
            <div className={styles.metric}>
              <div className={styles.metricLabel}>Mid Freq Energy</div>
              <div className={styles.metricValue}>
                {(report.features.spectral_profile.mid_band_energy * 100).toFixed(1)}%
              </div>
            </div>
            <div className={styles.metric}>
              <div className={styles.metricLabel}>High Freq Energy</div>
              <div className={styles.metricValue}>
                {(report.features.spectral_profile.high_band_energy * 100).toFixed(1)}%
              </div>
            </div>
            <div className={styles.metric}>
              <div className={styles.metricLabel}>Acoustic Spikes</div>
              <div className={styles.metricValue}>
                {report.features.temporal_profile.num_spikes}
              </div>
            </div>
          </div>
        </section>

        {/* Actions */}
        <section className={styles.actions}>
          <button onClick={handleDownloadPdf} className={styles.pdfButton}>
            <svg className={styles.buttonIcon} viewBox="0 0 24 24" fill="none" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
            </svg>
            Download PDF Report
          </button>
        </section>

        {/* Disclaimer */}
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
