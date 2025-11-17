/**
 * TypeScript type definitions for the GPU Soundcheck application.
 */

export type RiskLevel = 'likely_harmless' | 'monitor' | 'seek_support';

export interface SpectralProfile {
  low_band_energy: number;
  mid_band_energy: number;
  high_band_energy: number;
  dominant_frequency_hz: number;
  narrowband_tone_likelihood: number;
}

export interface TemporalProfile {
  loudness_variance: number;
  num_spikes: number;
}

export interface AudioFeatures {
  duration_seconds: number;
  avg_loudness_db: number;
  spectral_profile: SpectralProfile;
  temporal_profile: TemporalProfile;
}

export interface AnalyzeResponse {
  report_id: string;
  diagnosis_summary: string;
  detailed_explanation: string;
  risk_level: RiskLevel;
  confidence: number;
  warranty_report_text: string;
  features: AudioFeatures;
  shareable_url: string;
}

export interface ReportResponse {
  id: string;
  created_at: string;
  diagnosis_summary: string;
  detailed_explanation: string;
  risk_level: RiskLevel;
  confidence: number;
  warranty_report_text: string;
  features: AudioFeatures;
  user_notes?: string;
}
