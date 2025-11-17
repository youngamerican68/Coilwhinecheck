/**
 * API client for backend communication.
 */
import axios from 'axios';
import { AnalyzeResponse, ReportResponse } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Upload and analyze an audio file.
 */
export async function analyzeAudio(
  file: File,
  userNotes?: string
): Promise<AnalyzeResponse> {
  const formData = new FormData();
  formData.append('file', file);
  if (userNotes) {
    formData.append('user_notes', userNotes);
  }

  const response = await api.post<AnalyzeResponse>('/api/analyze', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
}

/**
 * Fetch an existing report by ID.
 */
export async function getReport(reportId: string): Promise<ReportResponse> {
  const response = await api.get<ReportResponse>(`/api/report/${reportId}`);
  return response.data;
}

/**
 * Get the URL for downloading a PDF report.
 */
export function getPdfDownloadUrl(reportId: string): string {
  return `${API_BASE_URL}/api/report/${reportId}/pdf`;
}
