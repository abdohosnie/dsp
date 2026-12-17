/**
 * Typed API client for communicating with the FastAPI DSP backend.
 */

import type {
  BackendHealthReport,
  EnhancementParams,
  EnhancementResponse,
  EvaluationMetrics,
} from "@/types/dsp";

const IS_STATIC_EXPORT = process.env.NEXT_PUBLIC_STATIC_EXPORT === "true";

export const API_BASE_URL = IS_STATIC_EXPORT
  ? ""
  : (process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000");

const REQUEST_TIMEOUT_MS = 30_000;

export class ApiError extends Error {
  status: number | null;

  constructor(message: string, status: number | null = null) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function parseErrorDetail(response: Response): Promise<string> {
  try {
    const contentType = response.headers.get("content-type") ?? "";
    if (contentType.includes("application/json")) {
      const payload = (await response.json()) as { detail?: unknown };
      if (typeof payload.detail === "string" && payload.detail.trim()) {
        return payload.detail;
      }
      if (Array.isArray(payload.detail)) {
        return payload.detail
          .map((item) =>
            typeof item === "object" && item !== null && "msg" in item
              ? String((item as { msg: unknown }).msg)
              : JSON.stringify(item),
          )
          .join("; ");
      }
    }
    const text = await response.text();
    if (text.trim()) return text.trim();
  } catch {
    // Fall through to HTTP status text.
  }
  return `Request failed with HTTP ${response.status} ${response.statusText}`.trim();
}

/**
 * Fetch the full backend health & per-function diagnostic report via the
 * Next.js server-side `/api/health` route (avoids browser `ERR_CONNECTION_REFUSED` console noise).
 */
export async function fetchBackendHealthReport(
  signal?: AbortSignal,
): Promise<BackendHealthReport> {
  const response = await fetch("/api/health", {
    method: "GET",
    cache: "no-store",
    signal,
  });
  return (await response.json()) as BackendHealthReport;
}

/**
 * Check whether the FastAPI backend is reachable.
 */
export async function checkBackendHealth(signal?: AbortSignal): Promise<boolean> {
  try {
    const report = await fetchBackendHealthReport(signal);
    return report.reachable;
  } catch {
    return false;
  }
}

/**
 * Send a noisy `.wav` file and DSP parameters to `POST /api/enhance`.
 */
export async function enhanceAudio(
  file: File,
  params: EnhancementParams,
): Promise<EnhancementResponse> {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("method", params.method);
  formData.append("frame_size", String(params.frame_size));
  formData.append("hop_size", String(params.hop_size));
  formData.append("alpha", String(params.alpha));
  formData.append("spectral_floor", String(params.spectral_floor));

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/api/enhance`, {
      method: "POST",
      body: formData,
      signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS),
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "TimeoutError") {
      throw new ApiError(
        `Enhancement request timed out after ${REQUEST_TIMEOUT_MS / 1000}s.`,
        408,
      );
    }
    throw new ApiError(
      `Could not reach backend at ${API_BASE_URL}. Make sure FastAPI (uvicorn) is running.`,
      null,
    );
  }

  if (!response.ok) {
    const detail = await parseErrorDetail(response);
    throw new ApiError(detail, response.status);
  }

  return (await response.json()) as EnhancementResponse;
}

/**
 * Send clean reference, noisy input, and enhanced `.wav` files to `POST /api/evaluate`
 * to compute objective SNR and Segmental SNR metrics.
 */
export async function evaluateAudio(
  cleanFile: File,
  noisyFile: File,
  enhancedFile: File,
  frameSize: number,
): Promise<EvaluationMetrics> {
  const formData = new FormData();
  formData.append("clean_file", cleanFile);
  formData.append("noisy_file", noisyFile);
  formData.append("enhanced_file", enhancedFile);
  formData.append("frame_size", String(frameSize));

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/api/evaluate`, {
      method: "POST",
      body: formData,
      signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS),
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "TimeoutError") {
      throw new ApiError(
        `Evaluation request timed out after ${REQUEST_TIMEOUT_MS / 1000}s.`,
        408,
      );
    }
    throw new ApiError(
      `Could not reach backend at ${API_BASE_URL} for SNR evaluation.`,
      null,
    );
  }

  if (!response.ok) {
    const detail = await parseErrorDetail(response);
    throw new ApiError(detail, response.status);
  }

  return (await response.json()) as EvaluationMetrics;
}

/**
 * Decode a base64-encoded WAV string into a browser `File` object.
 */
export function base64ToWavFile(base64: string, filename: string): File {
  const binary = atob(base64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) {
    bytes[i] = binary.charCodeAt(i);
  }
  return new File([bytes], filename, { type: "audio/wav" });
}
