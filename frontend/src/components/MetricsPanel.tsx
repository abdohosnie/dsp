"use client";

import { HugeiconsIcon } from "@hugeicons/react";
import { Analytics01Icon } from "@hugeicons/core-free-icons";
import type { EvaluationMetrics } from "@/types/dsp";

export interface MetricsPanelProps {
  /** Latest objective evaluation and latency metrics, or `null` before first run. */
  metrics: EvaluationMetrics | null;
  /** Whether enhancement or evaluation metrics are currently being computed. */
  isLoading?: boolean;
}

function formatLatency(ms: number): string {
  if (ms >= 1000) return `${(ms / 1000).toFixed(2)} s`;
  return `${ms.toFixed(1)} ms`;
}

export function MetricsPanel({
  metrics,
  isLoading = false,
}: MetricsPanelProps) {
  const snrDelta =
    metrics?.input_snr_db != null && metrics?.output_snr_db != null
      ? metrics.output_snr_db - metrics.input_snr_db
      : null;

  const items = [
    {
      label: "Input SNR",
      value:
        metrics?.input_snr_db != null
          ? `${metrics.input_snr_db.toFixed(2)} dB`
          : "—",
    },
    {
      label: "Output SNR",
      value:
        metrics?.output_snr_db != null
          ? `${metrics.output_snr_db.toFixed(2)} dB`
          : "—",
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
          ? formatLatency(metrics.processing_time_ms)
          : "—",
    },
  ];

  return (
    <section className="rounded-2xl border border-neutral-800/90 bg-neutral-950 p-4 sm:p-6">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2 sm:mb-4">
        <div className="flex items-center gap-2.5">
          <HugeiconsIcon
            icon={Analytics01Icon}
            size={20}
            strokeWidth={1.5}
            shapeRendering="geometricPrecision"
            className="shrink-0 text-neutral-300"
          />
          <h2 className="text-sm font-medium tracking-tight text-white sm:text-base">
            Evaluation Metrics
          </h2>
        </div>

        {snrDelta != null && !isLoading && (
          <span
            className={[
              "rounded-full border px-2.5 py-0.5 font-mono text-xs font-medium",
              snrDelta >= 0
                ? "border-emerald-900 bg-emerald-950/60 text-emerald-400"
                : "border-red-900 bg-red-950/60 text-red-400",
            ].join(" ")}
          >
            {snrDelta >= 0 ? "+" : ""}
            {snrDelta.toFixed(2)} dB SNR
          </span>
        )}
      </div>

      <div className="grid grid-cols-2 gap-2.5 sm:gap-3 xl:grid-cols-4">
        {items.map((item) => (
          <div
            key={item.label}
            className="min-w-0 rounded-xl border border-neutral-900 bg-black p-3 sm:p-4"
          >
            <p className="truncate text-xs text-neutral-400">{item.label}</p>
            {isLoading ? (
              <div className="mt-2 h-6 w-20 animate-pulse rounded-md bg-neutral-800" />
            ) : (
              <p className="mt-1.5 truncate font-mono text-base font-medium text-white sm:mt-2 sm:text-lg">
                {item.value}
              </p>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}
