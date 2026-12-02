/**
 * Typed API client for communicating with the FastAPI DSP backend.
 */

import type {
  EnhancementParams,
  EnhancementResponse,
  EvaluationMetrics,
} from "@/types/dsp";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

/**
 * Send a noisy `.wav` file and DSP parameters to `POST /api/enhance`.
 *
 * TODO (Frontend Engineer):
 *  1. Build a `FormData` payload appending `file`, `method`, `frame_size`,
 *     `hop_size`, `alpha`, and `spectral_floor`.
 *  2. Send a `POST` request to `${API_BASE_URL}/api/enhance`.
 *  3. Check `response.ok`; parse and surface backend error details if non-2xx.
 *  4. Parse and return the JSON `EnhancementResponse` (or decode WAV `Blob` if
 *     the team switches the endpoint to return raw `audio/wav` bytes).
 */
export async function enhanceAudio(
  file: File,
  params: EnhancementParams,
): Promise<EnhancementResponse> {
  void API_BASE_URL;
  void file;
  void params;
  throw new Error("TODO: Implement enhanceAudio() in src/lib/api.ts");
}

/**
 * Send clean reference, noisy input, and enhanced `.wav` files to `POST /api/evaluate`
 * to compute objective SNR and Segmental SNR metrics.
 *
 * TODO (Frontend Engineer):
 *  1. Build a `FormData` payload appending `clean_file`, `noisy_file`,
 *     `enhanced_file`, and optional `frame_size`.
 *  2. Send a `POST` request to `${API_BASE_URL}/api/evaluate`.
 *  3. Check `response.ok`; throw a descriptive error on failure.
 *  4. Parse and return `EvaluationMetrics`.
 */
export async function evaluateAudio(
  cleanFile: File,
  noisyFile: File,
  enhancedFile: File,
  frameSize = 512,
): Promise<EvaluationMetrics> {
  void API_BASE_URL;
  void cleanFile;
  void noisyFile;
  void enhancedFile;
  void frameSize;
  throw new Error("TODO: Implement evaluateAudio() in src/lib/api.ts");
}
