"""
Audio feature extraction using librosa.

This module processes uploaded audio files and extracts DSP features
that help characterize GPU noise patterns (coil whine, fan noise, etc.).
"""
import librosa
import numpy as np
from typing import Dict, Any
import soundfile as sf

from schemas import AudioFeatures, SpectralProfile, TemporalProfile


def extract_audio_features(audio_path: str) -> AudioFeatures:
    """
    Extract comprehensive audio features from a file.

    This function loads the audio, normalizes it, and computes:
    - Duration
    - Average loudness (RMS in dB)
    - Spectral characteristics (frequency bands, dominant frequency)
    - Temporal characteristics (variance, spikes)

    Args:
        audio_path: Path to the audio file (WAV, MP3, etc.)

    Returns:
        AudioFeatures: Structured feature set ready for LLM analysis

    Raises:
        Exception: If audio file cannot be loaded or processed
    """
    # Load audio file (librosa converts to mono and resamples to 22050 Hz by default)
    y, sr = librosa.load(audio_path, sr=22050, mono=True)

    # --- Basic metrics ---
    duration_seconds = float(librosa.get_duration(y=y, sr=sr))

    # RMS (Root Mean Square) energy -> convert to dB
    rms = librosa.feature.rms(y=y)[0]
    avg_loudness_db = float(librosa.amplitude_to_db([np.mean(rms)])[0])

    # --- Spectral analysis ---
    spectral_profile = _extract_spectral_features(y, sr)

    # --- Temporal analysis ---
    temporal_profile = _extract_temporal_features(y, sr, rms)

    return AudioFeatures(
        duration_seconds=duration_seconds,
        avg_loudness_db=avg_loudness_db,
        spectral_profile=spectral_profile,
        temporal_profile=temporal_profile
    )


def _extract_spectral_features(y: np.ndarray, sr: int) -> SpectralProfile:
    """
    Compute frequency-domain features.

    Analyzes energy distribution across frequency bands to identify
    characteristics like coil whine (narrowband high-frequency tone)
    vs. fan noise (broadband low-frequency).

    Args:
        y: Audio time series
        sr: Sample rate

    Returns:
        SpectralProfile: Frequency-domain features
    """
    # Compute Short-Time Fourier Transform
    stft = np.abs(librosa.stft(y))
    freqs = librosa.fft_frequencies(sr=sr)

    # Average power spectrum across time
    power_spectrum = np.mean(stft ** 2, axis=1)

    # Define frequency bands (Hz)
    low_band = (freqs >= 0) & (freqs < 500)
    mid_band = (freqs >= 500) & (freqs < 2000)
    high_band = (freqs >= 2000) & (freqs <= sr / 2)

    # Compute normalized energy in each band
    total_energy = np.sum(power_spectrum)
    low_band_energy = float(np.sum(power_spectrum[low_band]) / total_energy) if total_energy > 0 else 0.0
    mid_band_energy = float(np.sum(power_spectrum[mid_band]) / total_energy) if total_energy > 0 else 0.0
    high_band_energy = float(np.sum(power_spectrum[high_band]) / total_energy) if total_energy > 0 else 0.0

    # Find dominant frequency
    dominant_freq_idx = np.argmax(power_spectrum)
    dominant_frequency_hz = float(freqs[dominant_freq_idx])

    # Estimate narrowband tone likelihood
    # Higher spectral centroid + lower spectral bandwidth = more tonal (coil whine-like)
    spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
    spectral_bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]

    # Normalize and compute likelihood score
    avg_centroid = np.mean(spectral_centroids)
    avg_bandwidth = np.mean(spectral_bandwidth)

    # High centroid (>3000 Hz) + narrow bandwidth = likely coil whine
    narrowband_tone_likelihood = 0.0
    if avg_centroid > 3000:
        # Scale based on how high the centroid is
        centroid_score = min((avg_centroid - 3000) / 7000, 1.0)  # Peaks at 10 kHz
        # Lower bandwidth = more tonal
        bandwidth_score = max(1.0 - (avg_bandwidth / 4000), 0.0)
        narrowband_tone_likelihood = float((centroid_score + bandwidth_score) / 2.0)

    return SpectralProfile(
        low_band_energy=low_band_energy,
        mid_band_energy=mid_band_energy,
        high_band_energy=high_band_energy,
        dominant_frequency_hz=dominant_frequency_hz,
        narrowband_tone_likelihood=narrowband_tone_likelihood
    )


def _extract_temporal_features(y: np.ndarray, sr: int, rms: np.ndarray) -> TemporalProfile:
    """
    Compute time-domain features.

    Analyzes how the audio changes over time to detect instability,
    clicking sounds, or other transient events.

    Args:
        y: Audio time series
        sr: Sample rate
        rms: Pre-computed RMS energy

    Returns:
        TemporalProfile: Time-domain features
    """
    # Loudness variance (higher = more unstable/variable sound)
    loudness_variance = float(np.var(rms))

    # Detect spikes/clicks using onset detection
    # This finds sudden increases in energy, which might indicate bearing clicks or electrical arcing
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr)
    num_spikes = len(onset_frames)

    return TemporalProfile(
        loudness_variance=loudness_variance,
        num_spikes=num_spikes
    )


def validate_audio_file(file_path: str) -> bool:
    """
    Check if a file is a valid audio file that can be processed.

    Args:
        file_path: Path to the file to validate

    Returns:
        bool: True if valid audio file, False otherwise
    """
    try:
        # Attempt to load metadata without loading the full audio
        info = sf.info(file_path)
        # Check reasonable bounds (max 5 minutes, must have at least 1 channel)
        if info.duration > 300 or info.channels < 1:
            return False
        return True
    except Exception:
        return False
