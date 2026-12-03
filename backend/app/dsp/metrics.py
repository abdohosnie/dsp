"""Objective speech enhancement evaluation metrics (SNR and Segmental SNR)."""

import numpy as np


def calculate_snr(clean: np.ndarray, processed: np.ndarray) -> float:
    """Compute global Signal-to-Noise Ratio (SNR) in decibels (dB).

    Args:
        clean: 1-D clean reference time-domain signal.
        processed: 1-D noisy or enhanced time-domain signal.

    Returns:
        Global SNR in dB: `10 * log10(sum(clean^2) / sum((clean - processed)^2))`.

    TODO (Member 4 - Metrics & DSP Pipeline):
        1. Validate that `clean` and `processed` are 1-D arrays; truncate both to
           `min(len(clean), len(processed))` if lengths differ slightly.
        2. Compute residual noise `noise = clean - processed`.
        3. Compute `signal_power = np.sum(clean.astype(np.float64) ** 2)` and
           `noise_power = np.sum(noise.astype(np.float64) ** 2)`.
        4. Guard against zero noise power (`eps = 1e-12`) and return
           `float(10.0 * np.log10((signal_power + eps) / (noise_power + eps)))`.
    """
    _ = (clean, processed)
    raise NotImplementedError("TODO: Implement calculate_snr() in metrics.py")


def calculate_segmental_snr(
    clean: np.ndarray,
    processed: np.ndarray,
    frame_size: int,
) -> float:
    """Compute frame-by-frame Segmental SNR (SegSNR) in dB across active speech frames.

    Args:
        clean: 1-D clean reference time-domain signal.
        processed: 1-D noisy or enhanced time-domain signal.
        frame_size: Analysis frame length in samples (e.g., 256 or 512).

    Returns:
        Mean segmental SNR in dB averaged over active speech frames.

    TODO (Member 4 - Metrics & DSP Pipeline):
        1. Align `clean` and `processed` to equal length and split into non-overlapping
           (or 50% overlapping) frames of length `frame_size`.
        2. Skip silent reference frames whose energy is below a small threshold.
        3. For each active frame, compute frame SNR in dB and clamp to standard
           perceptual bounds (typically `[-10.0, 35.0]` dB).
        4. Return `float(np.mean(frame_snrs))` (handle the edge case of zero active frames).
    """
    _ = (clean, processed, frame_size)
    raise NotImplementedError("TODO: Implement calculate_segmental_snr() in metrics.py")
