# """Frequency-domain speech enhancement filters implemented from scratch."""

# import numpy as np


# def spectral_subtraction(
#     magnitude_spec: np.ndarray,
#     noise_power_spec: np.ndarray,
#     over_subtraction: float,
#     spectral_floor: float,
# ) -> np.ndarray:
#     """Apply Boll's spectral subtraction with over-subtraction and spectral flooring.

#     Args:
#         magnitude_spec: 2-D noisy magnitude spectrogram `|Y(k, t)|` of shape
#             `(num_freq_bins, num_frames)`.
#         noise_power_spec: Estimated noise power spectrum `|N(k)|^2` of shape
#             `(num_freq_bins,)` or `(num_freq_bins, num_frames)`.
#         over_subtraction: Over-subtraction factor `alpha >= 1.0` to attenuate residual noise.
#         spectral_floor: Spectral floor factor `beta` in `[0.0, 1.0]` to mitigate musical noise.

#     Returns:
#         2-D enhanced magnitude spectrogram `|S_hat(k, t)|` of shape `(num_freq_bins, num_frames)`.

#     TODO (Member 3 - Enhancement Filters):
#         1. Broadcast `noise_power_spec` to `(num_freq_bins, num_frames)` if it is 1-D.
#         2. Compute noisy power spectrum `Y_power = magnitude_spec ** 2`.
#         3. Subtract scaled noise power:
#            `clean_power = Y_power - over_subtraction * noise_power_spec`.
#         4. Apply spectral flooring to prevent negative power & reduce musical noise:
#            `floor_power = spectral_floor * Y_power` (or `spectral_floor * noise_power_spec`),
#            `enhanced_power = np.maximum(clean_power, floor_power)`.
#         5. Return `np.sqrt(enhanced_power)`.
#     """
#     _ = (magnitude_spec, noise_power_spec, over_subtraction, spectral_floor)
#     raise NotImplementedError("TODO: Implement spectral_subtraction() in filters.py")


# def wiener_filter(
#     magnitude_spec: np.ndarray,
#     noise_power_spec: np.ndarray,
#     min_gain: float,
# ) -> np.ndarray:
#     """Apply frequency-domain Wiener filtering to a noisy magnitude spectrogram.

#     Args:
#         magnitude_spec: 2-D noisy magnitude spectrogram `|Y(k, t)|` of shape
#             `(num_freq_bins, num_frames)`.
#         noise_power_spec: Estimated noise power spectrum `|N(k)|^2` of shape
#             `(num_freq_bins,)` or `(num_freq_bins, num_frames)`.
#         min_gain: Minimum allowed Wiener gain `G_min` in `[0.0, 1.0]` to avoid
#             complete spectral nulling and musical noise artifacts.

#     Returns:
#         2-D enhanced magnitude spectrogram `|S_hat(k, t)|` of shape `(num_freq_bins, num_frames)`.

#     TODO (Member 3 - Enhancement Filters):
#         1. Broadcast `noise_power_spec` to `(num_freq_bins, num_frames)` if it is 1-D.
#         2. Compute noisy power `Y_power = magnitude_spec ** 2`.
#         3. Compute a-posteriori SNR:
#            `gamma = Y_power / (noise_power_spec + 1e-10)`.
#         4. Estimate a-priori SNR `xi`:
#            - Simple ML estimate: `xi = np.maximum(gamma - 1.0, 0.0)`
#            - Optional stretch goal: Decision-Directed (Ephraim-Malah) recursive `xi` update.
#         5. Compute per-bin Wiener gain:
#            `gain = xi / (xi + 1.0)`.
#         6. Clamp gain to `[min_gain, 1.0]` and return `gain * magnitude_spec`.
#     """
#     _ = (magnitude_spec, noise_power_spec, min_gain)
#     raise NotImplementedError("TODO: Implement wiener_filter() in filters.py")




"""Frequency-domain speech enhancement filters implemented from scratch."""

import numpy as np


def spectral_subtraction(
    magnitude_spec: np.ndarray,
    noise_power_spec: np.ndarray,
    over_subtraction: float,
    spectral_floor: float,
) -> np.ndarray:
    """Apply Boll's spectral subtraction with over-subtraction and spectral flooring.

    Args:
        magnitude_spec: 2-D noisy magnitude spectrogram `|Y(k, t)|` of shape
            `(num_freq_bins, num_frames)`.
        noise_power_spec: Estimated noise power spectrum `|N(k)|^2` of shape
            `(num_freq_bins,)` or `(num_freq_bins, num_frames)`.
        over_subtraction: Over-subtraction factor `alpha >= 1.0` to attenuate residual noise.
        spectral_floor: Spectral floor factor `beta` in `[0.0, 1.0]` to mitigate musical noise.

    Returns:
        2-D enhanced magnitude spectrogram `|S_hat(k, t)|` of shape `(num_freq_bins, num_frames)`.
    """
    magnitude_spec = np.asarray(magnitude_spec, dtype=np.float64)
    noise_power_spec = np.asarray(noise_power_spec, dtype=np.float64)

    if magnitude_spec.ndim != 2:
        raise ValueError("magnitude_spec must be 2-D with shape (num_freq_bins, num_frames)")

    # 1. Broadcast noise_power_spec to (num_freq_bins, num_frames) if it is 1-D
    if noise_power_spec.ndim == 1:
        noise_power_spec = noise_power_spec[:, np.newaxis]

    if noise_power_spec.shape != magnitude_spec.shape:
        noise_power_spec = np.broadcast_to(noise_power_spec, magnitude_spec.shape)

    # 2. Compute noisy power spectrum
    Y_power = magnitude_spec ** 2

    # 3. Subtract scaled noise power
    clean_power = Y_power - over_subtraction * noise_power_spec

    # 4. Apply spectral flooring
    floor_power = spectral_floor * Y_power
    enhanced_power = np.maximum(clean_power, floor_power)

    # 5. Return enhanced magnitude
    return np.sqrt(np.maximum(enhanced_power, 0.0))


def wiener_filter(
    magnitude_spec: np.ndarray,
    noise_power_spec: np.ndarray,
    min_gain: float,
) -> np.ndarray:
    """Apply frequency-domain Wiener filtering to a noisy magnitude spectrogram.

    Args:
        magnitude_spec: 2-D noisy magnitude spectrogram `|Y(k, t)|` of shape
            `(num_freq_bins, num_frames)`.
        noise_power_spec: Estimated noise power spectrum `|N(k)|^2` of shape
            `(num_freq_bins,)` or `(num_freq_bins, num_frames)`.
        min_gain: Minimum allowed Wiener gain `G_min` in `[0.0, 1.0]` to avoid
            complete spectral nulling and musical noise artifacts.

    Returns:
        2-D enhanced magnitude spectrogram `|S_hat(k, t)|` of shape `(num_freq_bins, num_frames)`.
    """
    magnitude_spec = np.asarray(magnitude_spec, dtype=np.float64)
    noise_power_spec = np.asarray(noise_power_spec, dtype=np.float64)

    if magnitude_spec.ndim != 2:
        raise ValueError("magnitude_spec must be 2-D with shape (num_freq_bins, num_frames)")

    # 1. Broadcast noise_power_spec to (num_freq_bins, num_frames) if it is 1-D
    if noise_power_spec.ndim == 1:
        noise_power_spec = noise_power_spec[:, np.newaxis]

    if noise_power_spec.shape != magnitude_spec.shape:
        noise_power_spec = np.broadcast_to(noise_power_spec, magnitude_spec.shape)

    # 2. Compute noisy power
    Y_power = magnitude_spec ** 2

    # 3. A-posteriori SNR
    gamma = Y_power / (noise_power_spec + 1e-10)

    # 4. A-priori SNR (simple maximum-likelihood estimate)
    xi = np.maximum(gamma - 1.0, 0.0)

    # 5. Wiener gain
    gain = xi / (xi + 1.0)

    # 6. Clamp gain and apply
    gain = np.clip(gain, min_gain, 1.0)

    return gain * magnitude_spec
    