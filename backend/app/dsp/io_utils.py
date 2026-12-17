"""WAV audio I/O utilities.

Academic constraint: scipy is used ONLY for scipy.io.wavfile to read and
write raw PCM .wav files. No other audio/DSP libraries may be imported.
"""

import io

import numpy as np
from scipy.io import wavfile


def load_wav(file_bytes: bytes) -> tuple[int, np.ndarray]:
    """Decode WAV bytes into a mono float32 signal normalized to [-1.0, 1.0]."""
    if not isinstance(file_bytes, (bytes, bytearray, memoryview)) or len(file_bytes) == 0:
        raise ValueError("file_bytes must contain a non-empty WAV file.")

    try:
        sample_rate, data = wavfile.read(io.BytesIO(bytes(file_bytes)))
    except Exception as exc:
        raise ValueError("Unable to decode the supplied WAV data.") from exc

    sample_rate = int(sample_rate)
    if sample_rate <= 0:
        raise ValueError("The WAV sample rate must be positive.")

    data = np.asarray(data)
    if data.size == 0:
        raise ValueError("The WAV file contains no audio samples.")

    # Convert PCM samples to floating point using the full-scale value for
    # their integer representation. WAV 8-bit PCM is unsigned and centered
    # around 128; 16/32-bit PCM is signed.
    if data.dtype == np.uint8:
        signal = (data.astype(np.float32) - 128.0) / 128.0
    elif data.dtype.kind == "i":
        bits = data.dtype.itemsize * 8
        scale = float(2 ** (bits - 1))
        signal = data.astype(np.float32) / scale
    elif data.dtype.kind == "f":
        signal = data.astype(np.float32)
        if not np.all(np.isfinite(signal)):
            raise ValueError("The WAV audio contains NaN or infinite samples.")
        # Floating-point WAV files may legally contain values outside the
        # nominal range; constrain them to the documented output range.
        signal = np.clip(signal, -1.0, 1.0)
    else:
        raise ValueError(f"Unsupported WAV sample dtype: {data.dtype}")

    if signal.ndim == 2:
        # Average channels to create a single-channel mono signal.
        signal = np.mean(signal, axis=1, dtype=np.float32)
    elif signal.ndim != 1:
        raise ValueError("WAV audio must be mono or have a channel dimension.")

    signal = np.asarray(signal, dtype=np.float32)
    if signal.size == 0:
        raise ValueError("The WAV file contains no audio samples.")
    if not np.all(np.isfinite(signal)):
        raise ValueError("The decoded audio contains NaN or infinite samples.")

    signal = np.clip(signal, -1.0, 1.0).astype(np.float32, copy=False)
    return sample_rate, signal


def save_wav(sample_rate: int, signal: np.ndarray) -> bytes:
    """Encode a 1-D floating-point signal as 16-bit PCM WAV bytes."""
    if isinstance(sample_rate, bool) or not isinstance(sample_rate, (int, np.integer)):
        raise ValueError("sample_rate must be a positive integer.")
    if int(sample_rate) <= 0:
        raise ValueError("sample_rate must be a positive integer.")

    audio = np.asarray(signal)
    if audio.ndim != 1:
        raise ValueError("signal must be a one-dimensional mono array.")
    if audio.size == 0:
        raise ValueError("signal must contain at least one sample.")

    # Convert safely to float32 and replace invalid values before clipping.
    audio = audio.astype(np.float32, copy=False)
    audio = np.nan_to_num(audio, nan=0.0, posinf=1.0, neginf=-1.0)
    clipped = np.clip(audio, -1.0, 1.0)

    # 32767 is the largest positive value in signed 16-bit PCM.
    pcm16 = np.round(clipped * 32767.0).astype(np.int16)

    buffer = io.BytesIO()
    wavfile.write(buffer, int(sample_rate), pcm16)
    return buffer.getvalue()
