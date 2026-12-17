"""Short-Time Fourier Transform (STFT) and Inverse STFT implemented from scratch.

Academic constraint: No `numpy.fft` or `scipy.fft` is used inside the solution.
The 1-D FFT/IFFT is implemented from scratch using iterative radix-2 Cooley-Tukey
butterflies (with a direct DFT matrix fallback for non-power-of-2 lengths).
"""

import numpy as np


def _bit_reverse_indices(n: int) -> np.ndarray:
    """Compute bit-reversed index permutation for radix-2 Cooley-Tukey FFT."""
    bits = n.bit_length() - 1
    indices = np.arange(n, dtype=np.int64)
    reversed_idx = np.zeros(n, dtype=np.int64)
    for _ in range(bits):
        reversed_idx = (reversed_idx << 1) | (indices & 1)
        indices >>= 1
    return reversed_idx


def _fft_1d_batch(frames: np.ndarray, inverse: bool = False) -> np.ndarray:
    """Compute batched 1-D FFT or IFFT along axis 0 from scratch.

    Args:
        frames: 2-D array of shape `(n, num_frames)`.
        inverse: If True, compute the inverse FFT (divided by `n`).

    Returns:
        2-D complex128 array of shape `(n, num_frames)`.
    """
    x = np.asarray(frames, dtype=np.complex128)
    n, _ = x.shape
    if n == 1:
        return x.copy()

    sign = 1.0 if inverse else -1.0

    # Iterative radix-2 Cooley-Tukey FFT (vectorized across all frames at once)
    if (n & (n - 1)) == 0:
        data = x[_bit_reverse_indices(n), :].copy()
        size = 2
        while size <= n:
            half = size // 2
            k = np.arange(half, dtype=np.float64)
            twiddles = np.exp(sign * 2j * np.pi * k / size)[:, np.newaxis]

            # Reshape to (num_groups, size, num_frames) for vectorized butterflies
            groups = data.reshape(n // size, size, -1)
            even = groups[:, :half, :]
            odd = groups[:, half:, :] * twiddles[np.newaxis, :, :]
            top = even + odd
            bottom = even - odd
            groups[:, :half, :] = top
            groups[:, half:, :] = bottom
            size *= 2

        if inverse:
            data /= float(n)
        return data

    # General DFT fallback for non-power-of-2 frame sizes
    k = np.arange(n, dtype=np.float64)[:, np.newaxis]
    m = np.arange(n, dtype=np.float64)[np.newaxis, :]
    dft_matrix = np.exp(sign * 2j * np.pi * (k @ m) / n)
    out = dft_matrix @ x
    if inverse:
        out /= float(n)
    return out


def _rfft_batch(frames: np.ndarray) -> np.ndarray:
    """One-sided real FFT along axis 0 returning `n // 2 + 1` frequency bins."""
    n = frames.shape[0]
    full_spec = _fft_1d_batch(frames, inverse=False)
    return full_spec[: n // 2 + 1, :]


def _irfft_batch(one_sided_spec: np.ndarray, n: int) -> np.ndarray:
    """Inverse one-sided real FFT along axis 0 reconstructing `n` real samples."""
    # Reconstruct Hermitian-symmetric full spectrum of length n
    if n % 2 == 0:
        # Bins 1 .. n//2 - 1 mirrored in reverse order and conjugated
        mirror = np.conj(one_sided_spec[n // 2 - 1 : 0 : -1, :])
    else:
        mirror = np.conj(one_sided_spec[n // 2 : 0 : -1, :])
    full_spec = np.concatenate([one_sided_spec, mirror], axis=0)
    time_frames = _fft_1d_batch(full_spec, inverse=True)
    return np.real(time_frames)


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

    frames = np.empty((frame_size, num_frames), dtype=np.float64)
    for t in range(num_frames):
        start = t * hop_size
        frames[:, t] = padded[start : start + frame_size] * window

    return _rfft_batch(frames)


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
    stft_matrix = np.asarray(stft_matrix, dtype=np.complex128)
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
    output = np.zeros(total, dtype=np.float64)
    norm = np.zeros(total, dtype=np.float64)

    time_frames = _irfft_batch(stft_matrix, n=frame_size)
    win_sq = window**2

    for t in range(num_frames):
        start = t * hop_size
        output[start : start + frame_size] += time_frames[:, t] * window
        norm[start : start + frame_size] += win_sq

    valid = norm > 1e-8
    output[valid] /= norm[valid]

    # Skip the leading padding added by stft().
    pad = frame_size - hop_size
    result = output[pad : pad + original_length]
    return np.pad(result, (0, original_length - result.size)).astype(np.float32)
