"""Pydantic schemas for speech enhancement requests and evaluation metrics."""

import math
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MIN_FRAME_SIZE = 64
MAX_FRAME_SIZE = 4096


class EnhancementParams(BaseModel):
    """Configuration parameters for single-channel speech enhancement."""

    model_config = ConfigDict(extra="forbid")

    method: Literal["wiener", "spectral_subtraction"] = Field(
        default="wiener",
        description="Frequency-domain enhancement algorithm to apply.",
    )
    frame_size: int = Field(
        default=512,
        ge=MIN_FRAME_SIZE,
        le=MAX_FRAME_SIZE,
        description="STFT analysis frame length in samples (power of 2 between 64 and 4096).",
    )
    hop_size: int = Field(
        default=256,
        ge=1,
        le=MAX_FRAME_SIZE,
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

    @field_validator("frame_size")
    @classmethod
    def validate_power_of_two(cls, value: int) -> int:
        if value <= 0 or (value & (value - 1)) != 0:
            raise ValueError("frame_size must be a power of 2 (e.g., 256, 512, 1024, 2048).")
        return value

    @field_validator("alpha", "spectral_floor")
    @classmethod
    def validate_finite_float(cls, value: float) -> float:
        if not math.isfinite(value):
            raise ValueError("Parameter must be a finite number.")
        return value

    @model_validator(mode="after")
    def validate_hop_le_frame(self) -> "EnhancementParams":
        if self.hop_size > self.frame_size:
            raise ValueError(
                f"hop_size ({self.hop_size}) must be less than or equal to frame_size ({self.frame_size})."
            )
        return self


class EvaluationMetrics(BaseModel):
    """Objective quality and latency metrics for speech enhancement."""

    model_config = ConfigDict(extra="forbid")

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

    model_config = ConfigDict(extra="forbid")

    audio_base64: str = Field(
        ...,
        min_length=1,
        description="Base64-encoded 16-bit PCM WAV bytes of the enhanced audio.",
    )
    metrics: EvaluationMetrics = Field(
        ...,
        description="Execution latency and optional SNR metrics for the run.",
    )
