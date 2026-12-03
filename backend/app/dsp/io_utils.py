"""WAV audio I/O utilities.

Academic constraint: `scipy` is used ONLY for `scipy.io.wavfile` to read and
write raw PCM `.wav` files. No other audio/DSP libraries may be imported.
"""

import io

import numpy as np
from scipy.io import wavfile


def load_wav(file_bytes: bytes) -> tuple[int, np.ndarray]:
    """Decode raw .wav bytes into a mono float32 signal normalized to [-1.0, 1.0].

    Args:
        file_bytes: Raw bytes of an uploaded .wav file.

    Returns:
        A tuple `(sample_rate, signal)` where `sample_rate` is in Hz and
        `signal` is a 1-D `np.ndarray` of dtype `np.float32` in `[-1.0, 1.0]`.

    TODO (Member 2 - Audio I/O & Noise Estimation):
        1. Wrap `file_bytes` in `io.BytesIO(file_bytes)` and call `wavfile.read(...)`.
        2. Handle integer PCM dtypes (`int16`, `int32`, `uint8`) and float PCM (`float32`, `float64`):
           - Convert to `np.float32` and scale to `[-1.0, 1.0]` based on dtype bit depth.
        3. If the audio has multiple channels (`data.ndim == 2`), downmix to single-channel
           mono by averaging across channels (`np.mean(data, axis=1)`).
        4. Validate that the resulting 1-D array is non-empty and finite.
        5. Return `(int(sample_rate), mono_signal)`.
    """
    _ = (io, wavfile, file_bytes)
    raise NotImplementedError("TODO: Implement load_wav() in io_utils.py")


def save_wav(sample_rate: int, signal: np.ndarray) -> bytes:
    """Encode a 1-D float audio signal into 16-bit PCM .wav bytes.

    Args:
        sample_rate: Sampling rate in Hz.
        signal: 1-D floating-point audio array, expected roughly in `[-1.0, 1.0]`.

    Returns:
        Raw bytes representing a valid 16-bit signed PCM `.wav` file.

    TODO (Member 2 - Audio I/O & Noise Estimation):
        1. Ensure `signal` is a 1-D float array and replace any NaN/Inf values safely.
        2. Prevent clipping: either normalize if `max(abs(signal)) > 1.0` or clip to `[-1.0, 1.0]`
           using `np.clip(signal, -1.0, 1.0)`.
        3. Scale to 16-bit signed integer range (`np.int16(np.round(clipped * 32767.0))`).
        4. Write into an `io.BytesIO()` buffer via `wavfile.write(buf, sample_rate, pcm16)`.
        5. Return `buf.getvalue()`.
    """
    _ = (io, wavfile, sample_rate, signal)
    raise NotImplementedError("TODO: Implement save_wav() in io_utils.py")
