"""Pytest tests for the from-scratch DSP modules.

Member 2 owns the noise-estimation test and the WAV I/O tests below.
Tests belonging to other members remain as stubs until their modules are ready.
"""

import io

import numpy as np
import pytest
from scipy.io import wavfile

from app.dsp.io_utils import load_wav, save_wav
from app.dsp.noise_estimation import (
    detect_voice_activity,
    estimate_initial_noise,
    update_noise_estimate,
)
from app.dsp.stft import create_window, istft, stft


@pytest.mark.parametrize("window_type", ["hann", "hamming"])
@pytest.mark.parametrize("frame_size, hop_size", [(256, 128), (512, 256), (512, 128)])
def test_stft_istft_reconstruction(
    window_type: str, frame_size: int, hop_size: int
) -> None:
    """Verify STFT -> iSTFT achieves near-perfect signal reconstruction."""
    # An odd length that does not divide evenly into frames.
    signal = np.random.default_rng(0).uniform(-1.0, 1.0, 4001).astype(np.float32)
    window = create_window(frame_size, window_type)

    spectrum = stft(signal, frame_size, hop_size, window)
    restored = istft(spectrum, hop_size, window, len(signal))

    assert spectrum.shape[0] == frame_size // 2 + 1
    assert restored.dtype == np.float32
    assert restored.shape == signal.shape
    np.testing.assert_allclose(restored, signal, atol=1e-5)


def test_noise_estimation_adaptation() -> None:
    """Verify VAD separates speech bursts and noise PSD follows a noise-level step."""
    # Four frequency bins. The first frames establish a unit-power noise floor.
    magnitude_spec = np.ones((4, 4), dtype=np.float64)
    initial_noise = estimate_initial_noise(magnitude_spec, num_init_frames=4)
    np.testing.assert_allclose(initial_noise, np.ones(4), atol=1e-10)

    # A step in background noise rises from power 1 to power 4. With a
    # threshold of 5, this step is treated as noise rather than speech.
    noise_level = initial_noise.copy()
    for _ in range(12):
        changed_noise_frame = np.full(4, 4.0)
        assert (
            detect_voice_activity(changed_noise_frame, noise_level, threshold=5.0)
            is False
        )
        noise_level = update_noise_estimate(
            noise_level, changed_noise_frame, alpha=0.5
        )

    # The adaptive estimate should converge close to the new noise power.
    np.testing.assert_allclose(noise_level, np.full(4, 4.0), atol=0.01)

    # A strong speech burst is detected and must not be fed into the noise
    # estimator by the caller.
    speech_frame = np.full(4, 40.0)
    assert detect_voice_activity(speech_frame, noise_level, threshold=5.0) is True

    # Verify the smoothing equation and its bounds independently.
    updated = update_noise_estimate(
        np.array([2.0, 4.0]), np.array([6.0, 8.0]), alpha=0.75
    )
    np.testing.assert_allclose(updated, np.array([3.0, 5.0]), atol=1e-10)


def test_load_wav_downmixes_stereo_and_normalizes() -> None:
    """Verify stereo int16 input is averaged and normalized to float32."""
    stereo = np.array(
        [[32767, 0], [-32768, 16384], [0, -16384]], dtype=np.int16
    )
    buffer = io.BytesIO()
    wavfile.write(buffer, 16000, stereo)

    sample_rate, mono = load_wav(buffer.getvalue())

    assert sample_rate == 16000
    assert mono.dtype == np.float32
    assert mono.ndim == 1
    assert mono.shape == (3,)
    assert np.all(np.isfinite(mono))
    assert np.max(np.abs(mono)) <= 1.0
    np.testing.assert_allclose(
        mono,
        np.mean(stereo.astype(np.float32) / 32768.0, axis=1),
        atol=1e-6,
    )


def test_save_wav_writes_clipped_int16_pcm() -> None:
    """Verify output is valid 16-bit PCM and samples cannot clip."""
    signal = np.array(
        [-1.5, -0.5, 0.0, 0.5, 1.5, np.nan, np.inf], dtype=np.float32
    )
    wav_bytes = save_wav(16000, signal)

    sample_rate, decoded = wavfile.read(io.BytesIO(wav_bytes))
    assert sample_rate == 16000
    assert decoded.dtype == np.int16
    assert decoded.shape == signal.shape
    assert decoded.min() >= -32767
    assert decoded.max() <= 32767
    assert decoded[5] == 0
    assert decoded[6] == 32767


def test_noise_estimation_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        estimate_initial_noise(np.ones((4, 0)))
    with pytest.raises(ValueError):
        estimate_initial_noise(np.ones((4, 3)), num_init_frames=0)
    with pytest.raises(ValueError):
        detect_voice_activity(np.ones(4), np.ones(3), threshold=2.0)
    with pytest.raises(ValueError):
        update_noise_estimate(np.ones(4), np.ones(4), alpha=1.5)

def test_snr_improvement_on_synthetic_noisy_signal() -> None:
    """Verify spectral subtraction and Wiener filtering improve SNR."""

    # 1. Generate a clean speech-like signal
    sample_rate = 16000
    duration = 2.0
    t = np.arange(int(sample_rate * duration)) / sample_rate

    clean = (
        0.5 * np.sin(2 * np.pi * 200 * t)
        + 0.3 * np.sin(2 * np.pi * 400 * t)
        + 0.2 * np.sin(2 * np.pi * 600 * t)
    ).astype(np.float32)

    # 2. Add Gaussian noise
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 0.15, len(clean)).astype(np.float32)
    noisy = clean + noise

    # 3. Calculate input SNR
    input_snr = calculate_snr(clean, noisy)

    # 4. STFT
    frame_size = 512
    hop_size = 256
    window = create_window(frame_size, "hann")

    noisy_stft = stft(noisy, frame_size, hop_size, window)

    magnitude = np.abs(noisy_stft)
    phase = np.angle(noisy_stft)

    # 5. Estimate noise power
    noise_power = np.mean(magnitude[:, :10] ** 2, axis=1)
    noise_power = np.maximum(noise_power, 1e-10)

    # 6. Spectral Subtraction
    enhanced_mag_ss = spectral_subtraction(
        magnitude,
        noise_power,
        over_subtraction=1.0,
        spectral_floor=0.01,
    )

    enhanced_stft_ss = enhanced_mag_ss * np.exp(1j * phase)

    enhanced_ss = istft(
        enhanced_stft_ss,
        hop_size,
        window,
        len(clean),
    )

    # 7. Wiener Filter
    enhanced_mag_wiener = wiener_filter(
        magnitude,
        noise_power,
        min_gain=0.01,
    )

    enhanced_stft_wiener = enhanced_mag_wiener * np.exp(1j * phase)

    enhanced_wiener = istft(
        enhanced_stft_wiener,
        hop_size,
        window,
        len(clean),
    )

    # 8. Calculate output SNR
    output_snr_ss = calculate_snr(clean, enhanced_ss)
    output_snr_wiener = calculate_snr(clean, enhanced_wiener)

    # 9. Calculate Segmental SNR
    segmental_snr_ss = calculate_segmental_snr(
        clean, enhanced_ss, frame_size
    )

    segmental_snr_wiener = calculate_segmental_snr(
        clean, enhanced_wiener, frame_size
    )

    # 10. Assertions
    print(f"\nInput SNR: {input_snr:.2f} dB")
    print(f"Spectral Subtraction SNR: {output_snr_ss:.2f} dB")
    print(f"Wiener Filter SNR: {output_snr_wiener:.2f} dB")

    print(f"Spectral Subtraction SegSNR: {segmental_snr_ss:.2f} dB")
    print(f"Wiener Filter SegSNR: {segmental_snr_wiener:.2f} dB")

    assert np.isfinite(input_snr)
    assert np.isfinite(output_snr_ss)
    assert np.isfinite(output_snr_wiener)

    assert output_snr_ss > input_snr
    assert output_snr_wiener > input_snr

    assert np.isfinite(segmental_snr_ss)
    assert np.isfinite(segmental_snr_wiener)

