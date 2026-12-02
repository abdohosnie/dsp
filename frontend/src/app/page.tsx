"use client";

import { useState } from "react";
import { AudioUploader } from "@/components/AudioUploader";
import { ParameterControls } from "@/components/ParameterControls";
import { AudioComparisonPlayer } from "@/components/AudioComparisonPlayer";
import { MetricsPanel } from "@/components/MetricsPanel";
import {
  DEFAULT_ENHANCEMENT_PARAMS,
  type EnhancementParams,
  type EvaluationMetrics,
} from "@/types/dsp";

/**
 * Main workspace page assembling the 4 speech enhancement UI components.
 *
 * TODO (Frontend Engineer):
 *  1. Wire `handleFileSelect` to create/revoke `URL.createObjectURL(file)` for `noisyAudioUrl`.
 *  2. Wire `handleEnhance` to call `enhanceAudio(selectedFile, params)` from `@/lib/api`,
 *     decode the returned base64 WAV into a `Blob` URL for `enhancedAudioUrl`, and update `metrics`.
 *  3. If a clean reference file is also provided, call `evaluateAudio(...)` to populate
 *     `input_snr_db`, `output_snr_db`, and `segmental_snr_db`.
 *  4. Surface API or validation errors cleanly in a dismissible status banner.
 */
export default function HomePage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [params, setParams] = useState<EnhancementParams>(
    DEFAULT_ENHANCEMENT_PARAMS,
  );
  const [metrics] = useState<EvaluationMetrics | null>(null);

  const handleEnhance = () => {
    // TODO: Connect to enhanceAudio(selectedFile, params) in src/lib/api.ts
  };

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-6xl flex-col gap-6 px-4 py-10 sm:px-6 lg:px-8">
      <header className="flex flex-col gap-2 border-b border-neutral-900 pb-6">
        <p className="font-mono text-xs uppercase tracking-widest text-neutral-500">
          Digital Signal Processing · Single-Channel Speech Enhancement
        </p>
        <h1 className="text-2xl font-semibold tracking-tight text-white sm:text-3xl">
          Background Noise Removal Workbench
        </h1>
        <p className="max-w-2xl text-sm text-neutral-400">
          From-scratch frequency-domain speech enhancement using STFT, adaptive
          noise PSD estimation, Spectral Subtraction, and Wiener Filtering.
        </p>
      </header>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="flex flex-col gap-6 lg:col-span-5">
          <AudioUploader
            selectedFile={selectedFile}
            onFileSelect={setSelectedFile}
          />
          <ParameterControls
            params={params}
            onChange={setParams}
            onEnhance={handleEnhance}
            canEnhance={selectedFile !== null}
          />
        </div>

        <div className="flex flex-col gap-6 lg:col-span-7">
          <AudioComparisonPlayer
            noisyAudioUrl={null}
            enhancedAudioUrl={null}
            methodLabel={params.method}
          />
          <MetricsPanel metrics={metrics} />
        </div>
      </div>
    </main>
  );
}
