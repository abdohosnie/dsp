
"""Objective speech enhancement evaluation metrics (SNR and Segmental SNR)."""

import numpy as np


def calculate_snr(clean: np.ndarray, processed: np.ndarray) -> float:
    """Compute global Signal-to-Noise Ratio (SNR) in decibels (dB).

    Args:
        clean: 1-D clean reference time-domain signal.
        processed: 1-D noisy or enhanced time-domain signal.

    Returns:
        Global SNR in dB.
    """

    clean = np.asarray(clean)
    processed = np.asarray(processed)

    # Validate input dimensions.
    if clean.ndim != 1 or processed.ndim != 1:
        raise ValueError("clean and processed must be 1-D arrays")

    # Validate that signals are not empty.
    if clean.size == 0 or processed.size == 0:
        raise ValueError("Signals must not be empty")

    # Align signals to the same length.
    min_length = min(len(clean), len(processed))

    clean = clean[:min_length].astype(np.float64)
    processed = processed[:min_length].astype(np.float64)

    # Calculate residual noise.
    noise = clean - processed

    # Calculate signal and noise power.
    signal_power = np.sum(clean ** 2)
    noise_power = np.sum(noise ** 2)

    # Avoid division by zero and log of zero.
    eps = 1e-12

    snr = 10.0 * np.log10(
        (signal_power + eps) / (noise_power + eps)
    )

    return float(snr)


def calculate_segmental_snr(
    clean: np.ndarray,
    processed: np.ndarray,
    frame_size: int,
) -> float:
    """Compute mean Segmental SNR across active speech frames.

    Args:
        clean: 1-D clean reference time-domain signal.
        processed: 1-D noisy or enhanced time-domain signal.
        frame_size: Analysis frame length in samples.

    Returns:
        Mean segmental SNR in dB, averaged over active speech frames.
        Returns 0.0 if no active frames are found.
    """

    clean = np.asarray(clean)
    processed = np.asarray(processed)

    # Validate input dimensions.
    if clean.ndim != 1 or processed.ndim != 1:
        raise ValueError("clean and processed must be 1-D arrays")

    # Validate frame size.
    if (
        not isinstance(frame_size, (int, np.integer))
        or isinstance(frame_size, (bool, np.bool_))
        or frame_size <= 0
    ):
        raise ValueError("frame_size must be a positive integer")

    # Validate that signals are not empty.
    if clean.size == 0 or processed.size == 0:
        raise ValueError("Signals must not be empty")

    # Align signals to the same length.
    min_length = min(len(clean), len(processed))

    clean = clean[:min_length].astype(np.float64)
    processed = processed[:min_length].astype(np.float64)

    eps = 1e-12
    frame_snrs = []

    # Process non-overlapping frames.
    for start in range(0, min_length - frame_size + 1, frame_size):

        end = start + frame_size

        clean_frame = clean[start:end]
        processed_frame = processed[start:end]

        # Calculate reference signal power.
        signal_power = np.sum(clean_frame ** 2)

        # Skip silent or low-energy reference frames.
        if signal_power / frame_size < 1e-8:
            continue

        # Calculate residual noise.
        noise = clean_frame - processed_frame
        noise_power = np.sum(noise ** 2)

        # Calculate frame SNR.
        frame_snr = 10.0 * np.log10(
            (signal_power + eps) / (noise_power + eps)
        )

        # Clamp SNR to perceptual bounds.
        frame_snr = np.clip(frame_snr, -10.0, 35.0)

        frame_snrs.append(float(frame_snr))

    # Handle the case where no active frames exist.
    if not frame_snrs:
        return 0.0

    # Return the average segmental SNR.
    return float(np.mean(frame_snrs))
