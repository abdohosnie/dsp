"""Noise power spectral density (PSD) estimation and Voice Activity Detection."""

import numpy as np

_EPS = 1e-10


def _as_finite_nonnegative_array(values: np.ndarray, name: str) -> np.ndarray:
    """Convert input to float64 and validate finite, non-negative values."""
    array = np.asarray(values, dtype=np.float64)
    if not np.all(np.isfinite(array)):
        raise ValueError(f"{name} must contain only finite values.")
    if np.any(array < 0.0):
        raise ValueError(f"{name} must contain non-negative power values.")
    return array


def estimate_initial_noise(
    magnitude_spec: np.ndarray,
    num_init_frames: int = 10,
) -> np.ndarray:
    """Estimate initial noise PSD by averaging leading-frame power spectra."""
    magnitude = np.asarray(magnitude_spec, dtype=np.float64)
    if magnitude.ndim != 2:
        raise ValueError("magnitude_spec must be a 2-D array.")
    if magnitude.shape[0] == 0 or magnitude.shape[1] == 0:
        raise ValueError("magnitude_spec must contain frequency bins and frames.")
    if not np.all(np.isfinite(magnitude)):
        raise ValueError("magnitude_spec must contain only finite values.")
    if np.any(magnitude < 0.0):
        raise ValueError("magnitude_spec must contain non-negative magnitudes.")
    if isinstance(num_init_frames, bool) or not isinstance(
        num_init_frames, (int, np.integer)
    ):
        raise ValueError("num_init_frames must be a positive integer.")
    if num_init_frames <= 0:
        raise ValueError("num_init_frames must be greater than zero.")

    n_frames = min(int(num_init_frames), magnitude.shape[1])
    power_spec = magnitude[:, :n_frames] ** 2
    noise_psd = np.mean(power_spec, axis=1)
    return np.maximum(noise_psd, _EPS)


def detect_voice_activity(
    frame_power: np.ndarray,
    noise_power: np.ndarray,
    threshold: float,
) -> bool:
    """Return True when frame energy is sufficiently above the noise estimate.

    The decision metric is the ratio of total frame power to total estimated
    noise power. Consequently, ``threshold`` is a linear power ratio (not dB).
    """
    frame = _as_finite_nonnegative_array(frame_power, "frame_power")
    noise = _as_finite_nonnegative_array(noise_power, "noise_power")

    if frame.ndim != 1 or noise.ndim != 1:
        raise ValueError("frame_power and noise_power must be one-dimensional.")
    if frame.shape != noise.shape:
        raise ValueError("frame_power and noise_power must have matching shapes.")
    if frame.size == 0:
        raise ValueError("Power spectra must not be empty.")
    if not np.isfinite(threshold):
        raise ValueError("threshold must be finite.")

    energy_ratio = float(np.sum(frame) / (np.sum(noise) + _EPS))
    return bool(energy_ratio > float(threshold))


def update_noise_estimate(
    current_noise_power: np.ndarray,
    frame_power: np.ndarray,
    alpha: float,
) -> np.ndarray:
    """Update the noise PSD using first-order exponential smoothing."""
    current = _as_finite_nonnegative_array(
        current_noise_power, "current_noise_power"
    )
    frame = _as_finite_nonnegative_array(frame_power, "frame_power")

    if current.ndim != 1 or frame.ndim != 1:
        raise ValueError("Noise power arrays must be one-dimensional.")
    if current.shape != frame.shape:
        raise ValueError(
            "current_noise_power and frame_power must have matching shapes."
        )
    if current.size == 0:
        raise ValueError("Noise power arrays must not be empty.")
    if not np.isfinite(alpha) or not 0.0 <= float(alpha) <= 1.0:
        raise ValueError("alpha must be a finite value in [0.0, 1.0].")

    updated = float(alpha) * current + (1.0 - float(alpha)) * frame
    return np.maximum(updated, _EPS)
