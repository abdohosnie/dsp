"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { HugeiconsIcon } from "@hugeicons/react";
import {
  AlertCircleIcon,
  ArrowRight02Icon,
  Cancel01Icon,
} from "@hugeicons/core-free-icons";
import { AudioUploader } from "@/components/AudioUploader";
import {
  isParamsComplete,
  ParameterControls,
  type EnhanceButtonFeedback,
} from "@/components/ParameterControls";
import { AudioComparisonPlayer } from "@/components/AudioComparisonPlayer";
import { MetricsPanel } from "@/components/MetricsPanel";
import {
  ApiError,
  base64ToWavFile,
  checkBackendHealth,
  enhanceAudio,
  evaluateAudio,
} from "@/lib/api";
import type {
  BackendHealthState,
  EnhancementParams,
  EvaluationMetrics,
} from "@/types/dsp";

export default function HomePage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [referenceFile, setReferenceFile] = useState<File | null>(null);
  const [noisyAudioUrl, setNoisyAudioUrl] = useState<string | null>(null);
  const [enhancedAudioUrl, setEnhancedAudioUrl] = useState<string | null>(null);
  const [enhancedFileName, setEnhancedFileName] = useState<string>("enhanced.wav");

  const [params, setParams] = useState<Partial<EnhancementParams>>({});
  const [metrics, setMetrics] = useState<EvaluationMetrics | null>(null);
  const [isProcessing, setIsProcessing] = useState(false);
  const [errorBanner, setErrorBanner] = useState<string | null>(null);
  const [buttonFeedback, setButtonFeedback] =
    useState<EnhanceButtonFeedback | null>(null);
  const [backendHealth, setBackendHealth] =
    useState<BackendHealthState>("checking");

  const noisyUrlRef = useRef<string | null>(null);
  const enhancedUrlRef = useRef<string | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    checkBackendHealth(controller.signal).then((ok) => {
      if (!controller.signal.aborted) {
        setBackendHealth(ok ? "online" : "offline");
      }
    });
    return () => controller.abort();
  }, []);

  // Revoke any active object URLs on unmount
  useEffect(() => {
    return () => {
      if (noisyUrlRef.current) URL.revokeObjectURL(noisyUrlRef.current);
      if (enhancedUrlRef.current) URL.revokeObjectURL(enhancedUrlRef.current);
    };
  }, []);

  const handleFileSelect = (file: File | null) => {
    if (noisyUrlRef.current) {
      URL.revokeObjectURL(noisyUrlRef.current);
      noisyUrlRef.current = null;
    }
    if (enhancedUrlRef.current) {
      URL.revokeObjectURL(enhancedUrlRef.current);
      enhancedUrlRef.current = null;
    }

    setSelectedFile(file);
    setEnhancedAudioUrl(null);
    setMetrics(null);
    setErrorBanner(null);
    setButtonFeedback(null);

    if (file) {
      const url = URL.createObjectURL(file);
      noisyUrlRef.current = url;
      setNoisyAudioUrl(url);
    } else {
      setNoisyAudioUrl(null);
    }
  };

  const handleParamsChange = (nextParams: Partial<EnhancementParams>) => {
    setParams(nextParams);
    setButtonFeedback(null);
  };

  const handleEnhance = async () => {
    if (!selectedFile || !isParamsComplete(params)) return;

    setIsProcessing(true);
    setErrorBanner(null);
    setButtonFeedback(null);

    try {
      const response = await enhanceAudio(selectedFile, params);
      const baseName = selectedFile.name.replace(/\.wav$/i, "");
      const outName = `${baseName}_${params.method}.wav`;
      const enhancedFile = base64ToWavFile(response.audio_base64, outName);
      const nextUrl = URL.createObjectURL(enhancedFile);

      if (enhancedUrlRef.current) {
        URL.revokeObjectURL(enhancedUrlRef.current);
      }
      enhancedUrlRef.current = nextUrl;

      setEnhancedFileName(outName);
      setEnhancedAudioUrl(nextUrl);
      setMetrics(response.metrics);
      setButtonFeedback({
        type: "success",
        label: "Enhanced · Click to Re-run",
        detail: `Completed in ${response.metrics.processing_time_ms.toFixed(1)} ms`,
      });

      // If a clean reference file is also provided, compute real objective SNR metrics
      if (referenceFile) {
        try {
          const evalMetrics = await evaluateAudio(
            referenceFile,
            selectedFile,
            enhancedFile,
            params.frame_size,
          );
          setMetrics({
            ...evalMetrics,
            processing_time_ms: response.metrics.processing_time_ms,
          });
        } catch (evalErr) {
          const msg =
            evalErr instanceof ApiError
              ? `Enhanced audio succeeded, but SNR evaluation failed (${evalErr.status ?? "network"}): ${evalErr.message}`
              : "Enhanced audio succeeded, but objective SNR evaluation failed.";
          setErrorBanner(msg);
        }
      }
    } catch (err) {
      if (err instanceof ApiError) {
        const prefix = err.status ? `Backend HTTP ${err.status}: ` : "";
        const fullMsg = `${prefix}${err.message}`;
        setErrorBanner(fullMsg);
        setButtonFeedback({
          type: "error",
          label: err.status ? `Failed (HTTP ${err.status}) · Retry` : "Backend Offline · Retry",
          detail: err.message,
        });
        if (err.status === null) setBackendHealth("offline");
      } else {
        const msg =
          err instanceof Error ? err.message : "Unexpected error during enhancement.";
        setErrorBanner(msg);
        setButtonFeedback({
          type: "error",
          label: "Enhancement Failed · Retry",
          detail: msg,
        });
      }
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-6xl flex-col gap-4 px-4 py-6 sm:gap-6 sm:px-6 sm:py-10 lg:px-8">
      <header className="flex flex-col gap-3 border-b border-neutral-900 pb-4 sm:flex-row sm:items-end sm:justify-between sm:pb-6">
        <div className="flex flex-col gap-1.5 sm:gap-2">
          <p className="font-mono text-[11px] uppercase tracking-widest text-neutral-500 sm:text-xs">
            Digital Signal Processing · Single-Channel Speech Enhancement
          </p>
          <h1 className="text-xl font-semibold tracking-tight text-white sm:text-2xl md:text-3xl">
            Background Noise Removal Workbench
          </h1>
          <p className="max-w-2xl text-xs leading-relaxed text-neutral-400 sm:text-sm">
            From-scratch frequency-domain speech enhancement using STFT, adaptive
            noise PSD estimation, Spectral Subtraction, and Wiener Filtering.
          </p>
        </div>

        <Link
          href="/health"
          title="Open /health system & DSP module diagnostics"
          className="inline-flex w-fit shrink-0 items-center gap-2 rounded-full border border-neutral-800 bg-neutral-950 px-3 py-1.5 text-xs transition hover:border-neutral-600"
        >
          <span
            className={[
              "h-2 w-2 rounded-full",
              backendHealth === "online"
                ? "bg-emerald-400"
                : backendHealth === "offline"
                  ? "bg-red-500"
                  : "animate-pulse bg-neutral-500",
            ].join(" ")}
          />
          <span className="font-mono text-[11px] text-neutral-300">
            {backendHealth === "online"
              ? "API Online"
              : backendHealth === "offline"
                ? "API Offline"
                : "Checking API..."}
          </span>
          <span className="inline-flex items-center gap-1 font-mono text-[11px] text-neutral-500">
            <span>/health</span>
            <HugeiconsIcon
              icon={ArrowRight02Icon}
              size={13}
              strokeWidth={1.75}
              shapeRendering="geometricPrecision"
            />
          </span>
        </Link>
      </header>

      {errorBanner && (
        <div
          role="alert"
          className="flex items-start justify-between gap-3 rounded-2xl border border-red-900/70 bg-red-950/25 px-4 py-3 text-xs text-red-200 sm:text-sm"
        >
          <div className="flex items-start gap-2.5">
            <HugeiconsIcon
              icon={AlertCircleIcon}
              size={18}
              strokeWidth={1.5}
              shapeRendering="geometricPrecision"
              className="mt-0.5 shrink-0 text-red-400"
            />
            <span>{errorBanner}</span>
          </div>
          <button
            type="button"
            onClick={() => setErrorBanner(null)}
            aria-label="Dismiss error"
            className="shrink-0 rounded-lg p-1 text-red-300 transition hover:bg-red-950/60 hover:text-white"
          >
            <HugeiconsIcon
              icon={Cancel01Icon}
              size={15}
              strokeWidth={1.5}
              shapeRendering="geometricPrecision"
            />
          </button>
        </div>
      )}

      <div className="grid grid-cols-1 gap-4 sm:gap-6 lg:grid-cols-12">
        <div className="flex min-w-0 flex-col gap-4 sm:gap-6 lg:col-span-5">
          <AudioUploader
            selectedFile={selectedFile}
            onFileSelect={handleFileSelect}
            referenceFile={referenceFile}
            onReferenceSelect={setReferenceFile}
            disabled={isProcessing}
          />
          <ParameterControls
            params={params}
            onChange={handleParamsChange}
            onEnhance={() => void handleEnhance()}
            isProcessing={isProcessing}
            hasFile={selectedFile !== null}
            feedback={buttonFeedback}
          />
        </div>

        <div className="flex min-w-0 flex-col gap-4 sm:gap-6 lg:col-span-7">
          <AudioComparisonPlayer
            noisyAudioUrl={noisyAudioUrl}
            enhancedAudioUrl={enhancedAudioUrl}
            enhancedFileName={enhancedFileName}
            methodLabel={params.method}
          />
          <MetricsPanel metrics={metrics} isLoading={isProcessing} />
        </div>
      </div>
    </main>
  );
}
