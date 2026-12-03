"""Noise power spectral density (PSD) estimation and Voice Activity Detection (VAD)."""

import numpy as np


def estimate_initial_noise(
    magnitude_spec: np.ndarray,
    num_init_frames: int = 10,
) -> np.ndarray:
    """Estimate the initial noise power spectrum from leading noise-only frames.

    Args:
        magnitude_spec: 2-D magnitude spectrogram `|X(k, t)|` of shape
            `(num_freq_bins, num_frames)`.
        num_init_frames: Number of initial frames assumed to contain only background noise.

    Returns:
        1-D `np.ndarray` of shape `(num_freq_bins,)` representing initial noise
        power spectral density `|N(k)|^2`.

    TODO (Member 2 - Audio I/O & Noise Estimation):
        1. Clamp `n_frames = min(num_init_frames, magnitude_spec.shape[1])` and validate `n_frames > 0`.
        2. Compute frame power spectra `power_spec = magnitude_spec[:, :n_frames] ** 2`.
        3. Average across the time axis (`axis=1`) to obtain the initial noise PSD vector.
        4. Apply a small positive floor (e.g., `1e-10`) to prevent divide-by-zero downstream.
    """
    _ = (magnitude_spec, num_init_frames)
    raise NotImplementedError("TODO: Implement estimate_initial_noise() in noise_estimation.py")


def detect_voice_activity(
    frame_power: np.ndarray,
    noise_power: np.ndarray,
    threshold: float,
) -> bool:
    """Determine whether a single STFT frame contains active speech.

    Args:
        frame_power: 1-D power spectrum `|X(k, t)|^2` of the current frame.
        noise_power: 1-D current noise power spectrum estimate `|N(k, t)|^2`.
        threshold: Decision threshold (e.g., linear SNR ratio or dB energy threshold).

    Returns:
        `True` if speech activity is detected in the frame, `False` if noise-only.

    TODO (Member 2 - Audio I/O & Noise Estimation):
        1. Compute frame energy / a-posteriori SNR metric, e.g.:
           - Total energy ratio: `np.sum(frame_power) / (np.sum(noise_power) + 1e-10)`
           - Or mean log-SNR across frequency bins:
             `10.0 * np.log10(np.mean(frame_power / (noise_power + 1e-10)))`.
        2. Compare the computed metric against `threshold`.
        3. Return `bool(metric > threshold)`.
    """
    _ = (frame_power, noise_power, threshold)
    raise NotImplementedError("TODO: Implement detect_voice_activity() in noise_estimation.py")


def update_noise_estimate(
    current_noise_power: np.ndarray,
    frame_power: np.ndarray,
    alpha: float,
) -> np.ndarray:
    """Adapt the noise power spectrum estimate for non-stationary background noise.

    Args:
        current_noise_power: 1-D previous noise PSD estimate `N_prev(k)`.
        frame_power: 1-D power spectrum `|X(k, t)|^2` of a noise-only frame.
        alpha: Exponential smoothing factor in `[0.0, 1.0]` (higher = slower adaptation).

    Returns:
        1-D updated noise PSD estimate `N_new(k)` of shape `(num_freq_bins,)`.

    TODO (Member 2 - Audio I/O & Noise Estimation):
        1. Validate `0.0 <= alpha <= 1.0` and matching array shapes.
        2. Apply first-order recursive (exponential) smoothing:
           `updated = alpha * current_noise_power + (1.0 - alpha) * frame_power`.
        3. Ensure non-negative values with a tiny numerical floor (e.g., `1e-10`).
    """
    _ = (current_noise_power, frame_power, alpha)
    raise NotImplementedError("TODO: Implement update_noise_estimate() in noise_estimation.py")
