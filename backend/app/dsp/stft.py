"""Short-Time Fourier Transform (STFT) and Inverse STFT implemented from scratch."""

import numpy as np


def create_window(frame_size: int, window_type: str = "hann") -> np.ndarray:
    """Generate a 1-D analysis/synthesis window function from scratch.

    Args:
        frame_size: Window length N in samples (must be > 0).
        window_type: Window family name (`"hann"` or `"hamming"`).

    Returns:
        1-D `np.ndarray` of shape `(frame_size,)` and dtype `np.float32`.

    TODO (Member 1 - STFT & Reconstruction):
        1. Validate `frame_size > 0` and normalize `window_type.lower()`.
        2. Construct sample index array `n = np.arange(frame_size, dtype=np.float64)`.
        3. Implement periodic/symmetric window formulas from scratch (do NOT use `scipy.signal.get_window`):
           - Hann:    `0.5 - 0.5 * np.cos(2.0 * np.pi * n / frame_size)` (periodic for COLA)
           - Hamming: `0.54 - 0.46 * np.cos(2.0 * np.pi * n / frame_size)`
        4. Raise `ValueError` for unsupported `window_type`.
        5. Return window cast to `np.float32`.
    """
    _ = (frame_size, window_type)
    raise NotImplementedError("TODO: Implement create_window() in stft.py")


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

    TODO (Member 1 - STFT & Reconstruction):
        1. Validate `signal.ndim == 1`, `len(window) == frame_size`, and `0 < hop_size <= frame_size`.
        2. Pad the end (and optionally start) of `signal` with zeros so all samples
           are covered evenly by the last frame.
        3. Slice overlapping frames of length `frame_size` stepped by `hop_size`.
        4. Multiply each frame element-wise by `window`.
        5. Compute `np.fft.rfft(windowed_frame, n=frame_size)` for each frame.
        6. Stack frames into a 2-D complex array of shape `(frame_size // 2 + 1, num_frames)`.
    """
    _ = (signal, frame_size, hop_size, window)
    raise NotImplementedError("TODO: Implement stft() in stft.py")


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

    TODO (Member 1 - STFT & Reconstruction):
        1. Derive `frame_size = len(window)` and `num_frames = stft_matrix.shape[1]`.
        2. Allocate an output buffer and a window-squared normalization buffer of length
           `(num_frames - 1) * hop_size + frame_size`.
        3. For each frame `t`:
           - Compute `time_frame = np.fft.irfft(stft_matrix[:, t], n=frame_size)`.
           - Apply synthesis window `time_frame * window` and accumulate into output buffer.
           - Accumulate `window ** 2` into the normalization buffer at the same slice.
        4. Normalize output by dividing where `norm_buffer > 1e-8` (COLA normalization).
        5. Trim to `original_length` and return as `np.float32`.
    """
    _ = (stft_matrix, hop_size, window, original_length)
    raise NotImplementedError("TODO: Implement istft() in stft.py")
