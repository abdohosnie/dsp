/**
 * Shared TypeScript interfaces mirroring backend Pydantic schemas (`app/schemas/audio.py`).
 */

export type EnhancementMethod = "wiener" | "spectral_subtraction";

export interface EnhancementParams {
  method: EnhancementMethod;
  frame_size: number;
  hop_size: number;
  alpha: number;
  spectral_floor: number;
}

export interface EvaluationMetrics {
  input_snr_db: number | null;
  output_snr_db: number | null;
  segmental_snr_db: number | null;
  processing_time_ms: number;
}

export interface EnhancementResponse {
  audio_base64: string;
  metrics: EvaluationMetrics;
}

export const DEFAULT_ENHANCEMENT_PARAMS: EnhancementParams = {
  method: "wiener",
  frame_size: 512,
  hop_size: 256,
  alpha: 0.9,
  spectral_floor: 0.05,
};
