
"""End-to-end single-channel speech enhancement DSP pipeline orchestrator."""

import time
from typing import Any

import numpy as np

from app.schemas.audio import EnhancementParams

from app.dsp.io_utils import load_wav, save_wav
from app.dsp.stft import create_window, stft, istft
from app.dsp.noise_estimation import (
    estimate_initial_noise,
    detect_voice_activity,
    update_noise_estimate,
)
from app.dsp.filters import spectral_subtraction, wiener_filter


# VAD threshold: minimum frame-to-noise power ratio (~1.76 dB above noise floor)
# so quiet speech onsets are not mistaken for noise and subtracted.
VAD_THRESHOLD = 1.5


def run_enhancement_pipeline(
    file_bytes: bytes,
    params: EnhancementParams,
) -> tuple[bytes, dict[str, Any]]:
    """Run the full single-channel speech enhancement pipeline."""

    start_time = time.perf_counter()

    # 1. Load and normalize the input WAV audio.
    sample_rate, signal = load_wav(file_bytes)

    # 2. Create the analysis/synthesis window.
    window = create_window(params.frame_size, "hann")

    # 3. Convert the signal into the frequency domain.
    stft_matrix = stft(
        signal,
        params.frame_size,
        params.hop_size,
        window,
    )

    # 4. Separate magnitude and phase.
    mag = np.abs(stft_matrix)
    phase = np.angle(stft_matrix)

    # 5. Estimate the initial noise power spectrum.
    initial_noise = estimate_initial_noise(mag)

    current_noise = initial_noise.copy()

    num_freq_bins, num_frames = mag.shape

    # Store a noise estimate for every STFT frame.
    noise_power_spec = np.zeros(
        (num_freq_bins, num_frames),
        dtype=np.float64,
    )

    # 6. Update noise estimation frame by frame.
    for frame_index in range(num_frames):

        frame_power = mag[:, frame_index] ** 2

        # True means speech is detected.
        is_voice = detect_voice_activity(
            frame_power,
            current_noise,
            VAD_THRESHOLD,
        )

        # Update the noise estimate only during non-speech frames.
        if not is_voice:
            current_noise = update_noise_estimate(
                current_noise,
                frame_power,
                params.alpha,
            )

        noise_power_spec[:, frame_index] = current_noise

    # 7. Apply the selected enhancement algorithm.
    if params.method == "spectral_subtraction":

        enhanced_mag = spectral_subtraction(
            mag,
            noise_power_spec,
            over_subtraction=params.alpha,
            spectral_floor=params.spectral_floor,
        )

    elif params.method == "wiener":

        enhanced_mag = wiener_filter(
            mag,
            noise_power_spec,
            min_gain=params.spectral_floor,
        )

    else:
        raise ValueError(f"Unsupported enhancement method: {params.method}")

    # 8. Reconstruct the complex STFT using the original noisy phase.
    enhanced_stft = enhanced_mag * np.exp(1j * phase)

    # 9. Convert the enhanced signal back to the time domain.
    enhanced_signal = istft(
        enhanced_stft,
        params.hop_size,
        window,
        len(signal),
    )

    # 10. Encode the enhanced signal as WAV bytes.
    enhanced_wav_bytes = save_wav(
        sample_rate,
        enhanced_signal,
    )

    # 11. Calculate total processing time.
    end_time = time.perf_counter()

    processing_time_ms = (end_time - start_time) * 1000.0

    metrics = {
        "input_snr_db": None,
        "output_snr_db": None,
        "segmental_snr_db": None,
        "processing_time_ms": processing_time_ms,
    }

    return enhanced_wav_bytes, metrics
