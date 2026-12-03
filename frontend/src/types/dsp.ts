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

export interface AudioFileMetadata {
  name: string;
  sizeBytes: number;
  durationSec: number;
  sampleRate: number;
  channels: number;
}

export type BackendHealthState = "checking" | "online" | "offline";

export type CheckStatus = "ready" | "not_implemented" | "error";

export interface HealthCheckItem {
  name: string;
  module: string;
  file: string;
  status: CheckStatus;
  error: string | null;
}

export interface HealthSummary {
  total: number;
  ready: number;
  not_implemented: number;
  error: number;
}

export interface BackendHealthReport {
  reachable: boolean;
  backendUrl: string;
  status: string;
  timestamp: string;
  summary: HealthSummary | null;
  checks: HealthCheckItem[];
  connectionError: string | null;
}
