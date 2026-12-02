"""Pydantic schemas for speech enhancement requests and evaluation metrics."""

from typing import Literal

from pydantic import BaseModel, Field


class EnhancementParams(BaseModel):
    """Configuration parameters for single-channel speech enhancement."""

    method: Literal["wiener", "spectral_subtraction"] = Field(
        default="wiener",
        description="Frequency-domain enhancement algorithm to apply.",
    )
    frame_size: int = Field(
        default=512,
        gt=0,
        description="STFT analysis frame length in samples (typically a power of 2).",
    )
    hop_size: int = Field(
        default=256,
        gt=0,
        description="Hop size (stride) between consecutive STFT frames in samples.",
    )
    alpha: float = Field(
        default=0.9,
        ge=0.0,
        le=1.0,
        description=(
            "Exponential smoothing factor for noise PSD estimation "
            "(also used as smoothing / over-subtraction weight depending on method)."
        ),
    )
    spectral_floor: float = Field(
        default=0.05,
        ge=0.0,
        le=1.0,
        description=(
            "Minimum spectral gain / floor to suppress musical noise artifacts."
        ),
    )


class EvaluationMetrics(BaseModel):
    """Objective quality and latency metrics for speech enhancement."""

    input_snr_db: float | None = Field(
        default=None,
        description="Input Signal-to-Noise Ratio (dB) between clean and noisy signals.",
    )
    output_snr_db: float | None = Field(
        default=None,
        description="Output Signal-to-Noise Ratio (dB) between clean and enhanced signals.",
    )
    segmental_snr_db: float | None = Field(
        default=None,
        description="Average frame-level Segmental SNR (dB) across active speech frames.",
    )
    processing_time_ms: float = Field(
        ...,
        ge=0.0,
        description="Total DSP pipeline execution time in milliseconds.",
    )


class EnhancementResponse(BaseModel):
    """JSON response payload containing base64-encoded enhanced WAV and metrics."""

    audio_base64: str = Field(
        ...,
        description="Base64-encoded 16-bit PCM WAV bytes of the enhanced audio.",
    )
    metrics: EvaluationMetrics = Field(
        ...,
        description="Execution latency and optional SNR metrics for the run.",
    )
