"""Frequency-domain speech enhancement filters implemented from scratch."""

import numpy as np


def spectral_subtraction(
    magnitude_spec: np.ndarray,
    noise_power_spec: np.ndarray,
    over_subtraction: float,
    spectral_floor: float,
) -> np.ndarray:
    """Apply Boll/Berouti spectral subtraction with over-subtraction, noise-flooring,
    and 3-frame residual musical-noise suppression.

    Args:
        magnitude_spec: 2-D noisy magnitude spectrogram `|Y(k, t)|` of shape
            `(num_freq_bins, num_frames)`.
        noise_power_spec: Estimated noise power spectrum `|N(k)|^2` of shape
            `(num_freq_bins,)` or `(num_freq_bins, num_frames)`.
        over_subtraction: Over-subtraction factor `alpha >= 1.0` to attenuate noise peaks.
        spectral_floor: Spectral floor factor `beta` in `[0.0, 1.0]` to mitigate musical noise.

    Returns:
        2-D enhanced magnitude spectrogram `|S_hat(k, t)|` of shape `(num_freq_bins, num_frames)`.
    """
    magnitude_spec = np.asarray(magnitude_spec, dtype=np.float64)
    noise_power_spec = np.asarray(noise_power_spec, dtype=np.float64)

    if magnitude_spec.ndim != 2:
        raise ValueError(
            "magnitude_spec must be 2-D with shape (num_freq_bins, num_frames)"
        )

    if noise_power_spec.ndim == 1:
        noise_power_spec = noise_power_spec[:, np.newaxis]
    if noise_power_spec.shape != magnitude_spec.shape:
        noise_power_spec = np.broadcast_to(noise_power_spec, magnitude_spec.shape)

    num_bins, num_frames = magnitude_spec.shape
    y_power = magnitude_spec**2

    # Boll (1979) residual noise reduction: take 3-frame local minimum magnitude
    # in noise-dominated regions so isolated single-frame noise spikes disappear.
    if num_frames >= 3:
        padded_power = np.pad(y_power, ((0, 0), (1, 1)), mode="edge")
        min_neighbor_power = np.minimum(
            np.minimum(padded_power[:, :-2], padded_power[:, 1:-1]),
            padded_power[:, 2:],
        )
        is_noise_region = y_power < (2.0 * over_subtraction * noise_power_spec)
        effective_y_power = np.where(is_noise_region, min_neighbor_power, y_power)
    else:
        effective_y_power = y_power

    # Berouti power spectral subtraction with noise-proportional spectral floor
    clean_power = effective_y_power - over_subtraction * noise_power_spec
    floor_power = spectral_floor * noise_power_spec
    enhanced_power = np.maximum(clean_power, floor_power)

    _ = num_bins
    return np.sqrt(np.maximum(enhanced_power, 0.0))


def wiener_filter(
    magnitude_spec: np.ndarray,
    noise_power_spec: np.ndarray,
    min_gain: float,
) -> np.ndarray:
    """Apply Decision-Directed (Ephraim-Malah) frequency-domain Wiener filtering.

    Recursive a-priori SNR smoothing across frames suppresses isolated random
    noise spikes ("musical noise") far more effectively than memoryless Wiener gain
    while tracking speech formants cleanly.

    Args:
        magnitude_spec: 2-D noisy magnitude spectrogram `|Y(k, t)|` of shape
            `(num_freq_bins, num_frames)`.
        noise_power_spec: Estimated noise power spectrum `|N(k)|^2` of shape
            `(num_freq_bins,)` or `(num_freq_bins, num_frames)`.
        min_gain: Minimum allowed Wiener gain `G_min` in `[0.0, 1.0]`.

    Returns:
        2-D enhanced magnitude spectrogram `|S_hat(k, t)|` of shape `(num_freq_bins, num_frames)`.
    """
    magnitude_spec = np.asarray(magnitude_spec, dtype=np.float64)
    noise_power_spec = np.asarray(noise_power_spec, dtype=np.float64)

    if magnitude_spec.ndim != 2:
        raise ValueError(
            "magnitude_spec must be 2-D with shape (num_freq_bins, num_frames)"
        )

    if noise_power_spec.ndim == 1:
        noise_power_spec = noise_power_spec[:, np.newaxis]
    if noise_power_spec.shape != magnitude_spec.shape:
        noise_power_spec = np.broadcast_to(noise_power_spec, magnitude_spec.shape)

    num_bins, num_frames = magnitude_spec.shape
    y_power = magnitude_spec**2

    # Moderately over-estimate noise variance (1.35x) to suppress Rayleigh tail spikes
    # while keeping speech onset attenuation low.
    effective_noise = 1.35 * noise_power_spec + 1e-10
    dd_alpha = 0.85

    enhanced_mag = np.empty((num_bins, num_frames), dtype=np.float64)
    prev_clean_power = np.zeros(num_bins, dtype=np.float64)

    for t in range(num_frames):
        noise_t = effective_noise[:, t]
        gamma_t = y_power[:, t] / noise_t
        ml_xi = np.maximum(gamma_t - 1.0, 0.0)

        if t == 0:
            xi_t = ml_xi
        else:
            xi_t = dd_alpha * (prev_clean_power / noise_t) + (1.0 - dd_alpha) * ml_xi

        gain_t = np.clip(xi_t / (xi_t + 1.0), min_gain, 1.0)
        out_t = gain_t * magnitude_spec[:, t]
        enhanced_mag[:, t] = out_t
        prev_clean_power = out_t**2

    return enhanced_mag
