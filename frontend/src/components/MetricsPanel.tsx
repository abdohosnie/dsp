"use client";

import { HugeiconsIcon } from "@hugeicons/react";
import { Analytics01Icon } from "@hugeicons/core-free-icons";
import type { EvaluationMetrics } from "@/types/dsp";

export interface MetricsPanelProps {
  /** Latest objective evaluation and latency metrics, or `null` before first run. */
  metrics: EvaluationMetrics | null;
  /** Whether evaluation metrics are currently being computed. */
  isLoading?: boolean;
}

/**
 * Objective SNR and processing latency metrics display card.
 *
 * TODO (Frontend Engineer - feat/ui-metrics):
 *  1. Format `input_snr_db`, `output_snr_db`, and `segmental_snr_db` to 2 decimal
 *     places with `"dB"` units (show `"—"` when `null`, e.g., no clean reference).
 *  2. Compute and highlight SNR improvement delta (`output_snr_db - input_snr_db`)
 *     with positive/negative visual indicator.
 *  3. Display `processing_time_ms` formatted in ms (or seconds if >= 1000 ms).
 *  4. Add skeleton loading state when `isLoading` is true.
 */
export function MetricsPanel({
  metrics,
  isLoading = false,
}: MetricsPanelProps) {
  void isLoading;

  const items = [
    {
      label: "Input SNR",
      value:
        metrics?.input_snr_db != null ? `${metrics.input_snr_db.toFixed(2)} dB` : "—",
    },
    {
      label: "Output SNR",
      value:
        metrics?.output_snr_db != null ? `${metrics.output_snr_db.toFixed(2)} dB` : "—",
    },
    {
      label: "Segmental SNR",
      value:
        metrics?.segmental_snr_db != null
          ? `${metrics.segmental_snr_db.toFixed(2)} dB`
          : "—",
    },
    {
      label: "Processing Time",
      value:
        metrics?.processing_time_ms != null
          ? `${metrics.processing_time_ms.toFixed(1)} ms`
          : "—",
    },
  ];

  return (
    <section className="rounded-2xl border border-neutral-800 bg-neutral-950 p-6">
      <div className="mb-4 flex items-center gap-2.5">
        <HugeiconsIcon
          icon={Analytics01Icon}
          size={20}
          className="text-neutral-300"
        />
        <h2 className="text-base font-medium tracking-tight text-white">
          Evaluation Metrics
        </h2>
      </div>

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {items.map((item) => (
          <div
            key={item.label}
            className="rounded-xl border border-neutral-900 bg-black p-4"
          >
            <p className="text-xs text-neutral-400">{item.label}</p>
            <p className="mt-2 font-mono text-lg font-medium text-white">
              {item.value}
            </p>
          </div>
        ))}
      </div>

      <p className="mt-3 text-xs text-neutral-500">
        TODO: Add SNR delta badge and loading skeletons in MetricsPanel.tsx
      </p>
    </section>
  );
}
