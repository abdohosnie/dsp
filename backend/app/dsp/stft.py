"""Short-Time Fourier Transform (STFT) and Inverse STFT implemented from scratch."""

import numpy as np


def create_window(frame_size: int, window_type: str = "hann") -> np.ndarray:
    """Generate a 1-D analysis/synthesis window function from scratch.

    Args:
        frame_size: Window length N in samples (must be > 0).
        window_type: Window family name (`"hann"` or `"hamming"`).

    Returns:
        1-D `np.ndarray` of shape `(frame_size,)` and dtype `np.float32`.
    """
    if frame_size <= 0:
        raise ValueError("frame_size must be greater than zero.")

    n = np.arange(frame_size, dtype=np.float64)
    cosine = np.cos(2.0 * np.pi * n / frame_size)

    name = window_type.lower()
    if name == "hann":
        window = 0.5 - 0.5 * cosine
    elif name == "hamming":
        window = 0.54 - 0.46 * cosine
    else:
        raise ValueError(f"Unsupported window_type: {window_type!r}")

    return window.astype(np.float32)


def stft(
    signal: np.ndarray,
    frame_size: int,
    hop_size: int,
    window: np.ndarray,
) -> np.ndarray:
    """Compute the one-sided Short-Time Fourier Transform (STFT) of a mono signal.

    Args:
        signal: 1-D time-domain input signal of shape `(num_samples,)`.
        frame_size: Length of each analysis frame in samples.
        hop_size: Number of samples between adjacent frame starts.
        window: 1-D analysis window of shape `(frame_size,)`.

    Returns:
        2-D complex `np.ndarray` of shape `(num_freq_bins, num_frames)` where
        `num_freq_bins = frame_size // 2 + 1`.
    """
    signal = np.asarray(signal, dtype=np.float64)
    window = np.asarray(window, dtype=np.float64)
    if signal.ndim != 1 or signal.size == 0:
        raise ValueError("signal must be a non-empty 1-D array.")
    if window.shape != (frame_size,):
        raise ValueError("window must be 1-D with length frame_size.")
    if not 0 < hop_size <= frame_size:
        raise ValueError("hop_size must satisfy 0 < hop_size <= frame_size.")

    # Pad both ends so edge samples get the same frame overlap as middle ones.
    # istft() removes the same leading padding.
    pad = frame_size - hop_size
    covered = signal.size + 2 * pad
    num_frames = 1 + max(0, -(-(covered - frame_size) // hop_size))  # ceil
    total = (num_frames - 1) * hop_size + frame_size
    padded = np.pad(signal, (pad, total - pad - signal.size))

    result = np.empty((frame_size // 2 + 1, num_frames), dtype=np.complex128)
    for t in range(num_frames):
        start = t * hop_size
        frame = padded[start : start + frame_size] * window
        result[:, t] = np.fft.rfft(frame, n=frame_size)
    return result


def istft(
    stft_matrix: np.ndarray,
    hop_size: int,
    window: np.ndarray,
    original_length: int,
) -> np.ndarray:
    """Reconstruct a 1-D time-domain signal from its STFT via Overlap-Add (OLA).

    Args:
        stft_matrix: 2-D complex STFT matrix of shape `(num_freq_bins, num_frames)`.
        hop_size: Hop size in samples used during analysis.
        window: 1-D synthesis window of shape `(frame_size,)`.
        original_length: Original length of the time-domain signal prior to padding.

    Returns:
        1-D reconstructed time-domain signal of shape `(original_length,)` as `np.float32`.
    """
    window = np.asarray(window, dtype=np.float64)
    if window.ndim != 1 or window.size == 0:
        raise ValueError("window must be a non-empty 1-D array.")
    frame_size = window.size
    if stft_matrix.ndim != 2 or stft_matrix.shape[0] != frame_size // 2 + 1:
        raise ValueError("stft_matrix must have frame_size // 2 + 1 rows.")
    if not 0 < hop_size <= frame_size:
        raise ValueError("hop_size must satisfy 0 < hop_size <= frame_size.")
    if original_length < 0:
        raise ValueError("original_length must not be negative.")

    num_frames = stft_matrix.shape[1]
    total = (num_frames - 1) * hop_size + frame_size
    output = np.zeros(total)
    norm = np.zeros(total)
    for t in range(num_frames):
        start = t * hop_size
        frame = np.fft.irfft(stft_matrix[:, t], n=frame_size)
        output[start : start + frame_size] += frame * window
        norm[start : start + frame_size] += window**2

    valid = norm > 1e-8
    output[valid] /= norm[valid]

    # Skip the leading padding added by stft().
    pad = frame_size - hop_size
    result = output[pad : pad + original_length]
    return np.pad(result, (0, original_length - result.size)).astype(np.float32)
