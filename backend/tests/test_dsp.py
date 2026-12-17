"""Pytest tests for the from-scratch DSP modules.

Member 2 owns the noise-estimation test and the WAV I/O tests below.
Tests belonging to other members remain as stubs until their modules are ready.
"""

import io

import numpy as np
import pytest
from scipy.io import wavfile

from app.dsp.io_utils import load_wav, save_wav
from app.dsp.metrics import calculate_segmental_snr, calculate_snr
from app.dsp.noise_estimation import (
    detect_voice_activity,
    estimate_initial_noise,
    update_noise_estimate,
)
from app.dsp.pipeline import run_enhancement_pipeline
from app.dsp.stft import _rfft_batch, create_window, istft, stft
from app.schemas.audio import EnhancementParams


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

def test_from_scratch_fft_matches_numpy_fft() -> None:
    """Verify our from-scratch radix-2 FFT matches numpy.fft.rfft (verification only)."""
    rng = np.random.default_rng(42)
    frames = rng.standard_normal((512, 8))
    ours = _rfft_batch(frames)
    ref = np.fft.rfft(frames, axis=0)
    np.testing.assert_allclose(ours, ref, atol=1e-10)


@pytest.mark.parametrize("method", ["spectral_subtraction", "wiener"])
def test_snr_improvement_on_synthetic_noisy_signal(method: str) -> None:
    """Verify spectral subtraction and Wiener filtering improve SNR on noisy audio."""
    sample_rate = 16000
    duration_sec = 2.0
    n_samples = int(sample_rate * duration_sec)
    t = np.arange(n_samples, dtype=np.float64) / sample_rate

    # Clean harmonic speech-like signal with 0.4s leading silence for noise estimation
    clean = np.zeros(n_samples, dtype=np.float64)
    active = t >= 0.4
    envelope = np.sin(np.pi * (t[active] - 0.4) / 1.6)
    clean[active] = (
        0.45 * np.sin(2.0 * np.pi * 220.0 * t[active])
        + 0.25 * np.sin(2.0 * np.pi * 440.0 * t[active])
        + 0.15 * np.sin(2.0 * np.pi * 660.0 * t[active])
    ) * envelope

    # Stationary background noise (white + low-frequency fan hum) scaled to ~5 dB SNR
    rng = np.random.default_rng(123)
    raw_noise = rng.standard_normal(n_samples) + 0.5 * np.sin(
        2.0 * np.pi * 120.0 * t
    )
    target_snr_db = 5.0
    sig_power = np.sum(clean**2)
    noise_power = np.sum(raw_noise**2)
    scale = np.sqrt(sig_power / (noise_power * (10.0 ** (target_snr_db / 10.0))))
    noisy = np.clip(clean + scale * raw_noise, -1.0, 1.0).astype(np.float32)
    clean_f32 = clean.astype(np.float32)

    noisy_bytes = save_wav(sample_rate, noisy)
    params = EnhancementParams(
        method=method,
        frame_size=512,
        hop_size=256,
        alpha=0.9,
        spectral_floor=0.05,
    )
    enhanced_bytes, metrics = run_enhancement_pipeline(noisy_bytes, params)
    out_sr, enhanced = load_wav(enhanced_bytes)

    assert out_sr == sample_rate
    assert metrics["processing_time_ms"] >= 0.0

    input_snr = calculate_snr(clean_f32, noisy)
    output_snr = calculate_snr(clean_f32, enhanced)
    seg_snr = calculate_segmental_snr(clean_f32, enhanced, frame_size=512)

    assert output_snr > input_snr, (
        f"{method} failed to improve SNR: input={input_snr:.2f} dB, output={output_snr:.2f} dB"
    )
    assert -10.0 <= seg_snr <= 35.0
