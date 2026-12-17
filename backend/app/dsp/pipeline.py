"""End-to-end single-channel speech enhancement DSP pipeline orchestrator."""

import time
from typing import Any

import numpy as np

from app.dsp.filters import spectral_subtraction, wiener_filter
from app.dsp.io_utils import load_wav, save_wav
from app.dsp.noise_estimation import (
    detect_voice_activity,
    estimate_initial_noise,
    update_noise_estimate,
)
from app.dsp.stft import create_window, istft, stft
from app.schemas.audio import EnhancementParams

# VAD threshold: minimum frame-to-noise power ratio (~1.76 dB above noise floor)
VAD_THRESHOLD = 1.5


def _select_initial_noise_frames(
    mag: np.ndarray,
    frame_size: int,
    hop_size: int,
) -> np.ndarray:
    """Select clean noise-only frames without leading STFT zero-pad dilution or speech bursts.

    Skips edge frames overlapping STFT's leading/trailing zero-padding and picks the
    quietest ~20% of interior frames (at least 6 frames) so initial noise PSD is accurate
    even if the speaker starts talking immediately at t=0.
    """
    _, num_frames = mag.shape
    edge_skip = max(1, (frame_size - hop_size + hop_size - 1) // hop_size)

    if num_frames > 2 * edge_skip + 4:
        interior = mag[:, edge_skip : num_frames - edge_skip]
    else:
        interior = mag

    frame_energies = np.sum(interior**2, axis=0)
    n_quiet = max(min(6, interior.shape[1]), int(np.ceil(0.20 * interior.shape[1])))
    quiet_indices = np.argsort(frame_energies)[:n_quiet]
    return interior[:, quiet_indices]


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

    # 5. Estimate initial noise PSD from quiet unpadded frames.
    quiet_frames = _select_initial_noise_frames(
        mag, params.frame_size, params.hop_size
    )
    initial_noise = estimate_initial_noise(
        quiet_frames, num_init_frames=quiet_frames.shape[1]
    )
    current_noise = initial_noise.copy()

    num_freq_bins, num_frames = mag.shape
    noise_power_spec = np.zeros((num_freq_bins, num_frames), dtype=np.float64)

    edge_skip = max(1, (params.frame_size - params.hop_size + hop_size_safe(params.hop_size) - 1) // hop_size_safe(params.hop_size))

    # 6. Update noise estimation frame by frame during non-speech interior frames.
    for frame_index in range(num_frames):
        frame_power = mag[:, frame_index] ** 2
        is_edge = frame_index < edge_skip or frame_index >= (num_frames - edge_skip)

        if not is_edge:
            is_voice = detect_voice_activity(
                frame_power,
                current_noise,
                VAD_THRESHOLD,
            )
            if not is_voice:
                current_noise = update_noise_estimate(
                    current_noise,
                    frame_power,
                    params.alpha,
                )

        noise_power_spec[:, frame_index] = current_noise

    # 7. Apply the selected enhancement algorithm.
    if params.method == "spectral_subtraction":
        # Map alpha in [0, 1] to Boll over-subtraction factor in [1.2, 3.7]
        over_subtraction = 1.2 + 2.5 * params.alpha
        enhanced_mag = spectral_subtraction(
            mag,
            noise_power_spec,
            over_subtraction=over_subtraction,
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
    processing_time_ms = (time.perf_counter() - start_time) * 1000.0

    metrics = {
        "input_snr_db": None,
        "output_snr_db": None,
        "segmental_snr_db": None,
        "processing_time_ms": processing_time_ms,
    }

    return enhanced_wav_bytes, metrics


def hop_size_safe(hop_size: int) -> int:
    return max(1, int(hop_size))
