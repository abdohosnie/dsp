"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { HugeiconsIcon } from "@hugeicons/react";
import {
  AlertCircleIcon,
  ArrowLeft02Icon,
  CheckmarkCircle02Icon,
  RefreshIcon,
} from "@hugeicons/core-free-icons";
import { fetchBackendHealthReport } from "@/lib/api";
import { Button } from "@/components/ui";
import type {
  BackendHealthReport,
  CheckStatus,
  HealthCheckItem,
} from "@/types/dsp";

function statusBadgeStyle(status: CheckStatus): string {
  switch (status) {
    case "ready":
      return "border-emerald-900 bg-emerald-950/60 text-emerald-400";
    case "not_implemented":
      return "border-amber-900/80 bg-amber-950/40 text-amber-300";
    case "error":
      return "border-red-900/80 bg-red-950/50 text-red-400";
  }
}

function statusLabel(status: CheckStatus): string {
  switch (status) {
    case "ready":
      return "Ready";
    case "not_implemented":
      return "Not Implemented";
    case "error":
      return "Error";
  }
}

export default function HealthPage() {
  const [report, setReport] = useState<BackendHealthReport | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const loadReport = useCallback(async () => {
    setIsLoading(true);
    try {
      const next = await fetchBackendHealthReport();
      setReport(next);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    fetchBackendHealthReport(controller.signal)
      .then((next) => {
        if (!controller.signal.aborted) {
          setReport(next);
          setIsLoading(false);
        }
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setIsLoading(false);
        }
      });
    return () => controller.abort();
  }, []);

  // Group checks by module preserving backend order
  const grouped = (report?.checks ?? []).reduce<
    Array<{ module: string; items: HealthCheckItem[] }>
  >((acc, item) => {
    const existing = acc.find((group) => group.module === item.module);
    if (existing) {
      existing.items.push(item);
    } else {
      acc.push({ module: item.module, items: [item] });
    }
    return acc;
  }, []);

  return (
    <main className="mx-auto flex min-h-screen w-full max-w-5xl flex-col gap-5 px-4 py-6 sm:gap-6 sm:px-6 sm:py-10 lg:px-8">
      <header className="flex flex-col gap-3 border-b border-neutral-900 pb-4 sm:flex-row sm:items-end sm:justify-between sm:pb-6">
        <div className="flex flex-col gap-1.5">
          <Link
            href="/"
            className="inline-flex w-fit items-center gap-1.5 font-mono text-xs text-neutral-400 transition hover:text-white"
          >
            <HugeiconsIcon
              icon={ArrowLeft02Icon}
              size={14}
              strokeWidth={1.75}
              shapeRendering="geometricPrecision"
            />
            <span>Back to Workbench</span>
          </Link>
          <h1 className="text-xl font-semibold tracking-tight text-white sm:text-2xl md:text-3xl">
            System &amp; DSP Module Health
          </h1>
          <p className="max-w-2xl text-xs leading-relaxed text-neutral-400 sm:text-sm">
            Live probe results for every backend DSP function and API endpoint.
            Unimplemented stubs and runtime exceptions are shown directly below.
          </p>
        </div>

        <Button
          variant="secondary"
          size="sm"
          disabled={isLoading}
          onClick={() => void loadReport()}
          className="w-fit shrink-0"
        >
          <HugeiconsIcon
            icon={RefreshIcon}
            size={14}
            strokeWidth={1.5}
            shapeRendering="geometricPrecision"
            className={isLoading ? "animate-spin" : ""}
          />
          {isLoading ? "Probing..." : "Re-run Probes"}
        </Button>
      </header>

      {/* Summary Cards */}
      <section className="grid grid-cols-2 gap-2.5 sm:grid-cols-4 sm:gap-3">
        <div className="rounded-2xl border border-neutral-800/90 bg-neutral-950 p-4">
          <p className="text-xs text-neutral-400">Backend API</p>
          <p className="mt-2 flex items-center gap-2 font-mono text-base font-medium text-white sm:text-lg">
            <span
              className={[
                "h-2.5 w-2.5 rounded-full",
                isLoading
                  ? "animate-pulse bg-neutral-500"
                  : report?.reachable
                    ? "bg-emerald-400"
                    : "bg-red-500",
              ].join(" ")}
            />
            {isLoading ? "Checking" : report?.reachable ? "Online" : "Offline"}
          </p>
        </div>

        <div className="rounded-2xl border border-neutral-800/90 bg-neutral-950 p-4">
          <p className="text-xs text-neutral-400">Ready</p>
          <p className="mt-2 font-mono text-base font-medium text-emerald-400 sm:text-lg">
            {report?.summary != null
              ? `${report.summary.ready} / ${report.summary.total}`
              : "—"}
          </p>
        </div>

        <div className="rounded-2xl border border-neutral-800/90 bg-neutral-950 p-4">
          <p className="text-xs text-neutral-400">Not Implemented</p>
          <p className="mt-2 font-mono text-base font-medium text-amber-300 sm:text-lg">
            {report?.summary != null ? report.summary.not_implemented : "—"}
          </p>
        </div>

        <div className="rounded-2xl border border-neutral-800/90 bg-neutral-950 p-4">
          <p className="text-xs text-neutral-400">Errors</p>
          <p className="mt-2 font-mono text-base font-medium text-red-400 sm:text-lg">
            {report?.summary != null ? report.summary.error : "—"}
          </p>
        </div>
      </section>

      {/* Connection Error Banner when FastAPI is offline */}
      {report && !report.reachable && (
        <section
          role="alert"
          className="rounded-2xl border border-red-900/70 bg-red-950/25 p-4 sm:p-5"
        >
          <div className="flex items-start gap-3">
            <HugeiconsIcon
              icon={AlertCircleIcon}
              size={20}
              strokeWidth={1.5}
              shapeRendering="geometricPrecision"
              className="mt-0.5 shrink-0 text-red-400"
            />
            <div className="min-w-0 space-y-2">
              <h2 className="text-sm font-medium text-red-200">
                FastAPI Backend Unreachable
              </h2>
              <p className="wrap-break-word text-xs text-red-300/90">
                {report.connectionError}
              </p>
              <div className="rounded-xl border border-red-900/50 bg-black/70 px-3 py-2 font-mono text-xs text-neutral-300">
                cd backend &amp;&amp; uvicorn app.main:app --reload --port 8000
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Per-Module Function Diagnostics */}
      {grouped.length > 0 && (
        <div className="space-y-4">
          {grouped.map((group) => (
            <section
              key={group.module}
              className="rounded-2xl border border-neutral-800/90 bg-neutral-950 p-4 sm:p-6"
            >
              <h2 className="mb-3 text-sm font-medium tracking-tight text-white sm:text-base">
                {group.module}
              </h2>

              <div className="space-y-2.5">
                {group.items.map((item) => (
                  <div
                    key={`${item.file}:${item.name}`}
                    className="rounded-xl border border-neutral-900 bg-black p-3.5"
                  >
                    <div className="flex items-start justify-between gap-3">
                      <div className="min-w-0 flex-1">
                        <p className="truncate font-mono text-xs font-medium text-white sm:text-sm">
                          {item.name}
                        </p>
                        <p className="mt-0.5 truncate font-mono text-[11px] text-neutral-500">
                          {item.file}
                        </p>
                      </div>

                      <span
                        className={[
                          "inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-full border px-2.5 py-0.5 font-mono text-[11px] font-medium",
                          statusBadgeStyle(item.status),
                        ].join(" ")}
                      >
                        {item.status === "ready" && (
                          <HugeiconsIcon
                            icon={CheckmarkCircle02Icon}
                            size={13}
                            strokeWidth={1.75}
                            shapeRendering="geometricPrecision"
                          />
                        )}
                        {statusLabel(item.status)}
                      </span>
                    </div>

                    {item.error && (
                      <div className="mt-2.5 rounded-lg border border-neutral-800 bg-neutral-950 px-3 py-2 font-mono text-xs text-neutral-300 wrap-break-word">
                        {item.error}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </section>
          ))}
        </div>
      )}

      {report && (
        <footer className="flex flex-wrap items-center justify-between gap-2 border-t border-neutral-900 pt-4 font-mono text-[11px] text-neutral-500">
          <span>Target: {report.backendUrl}/health</span>
          <span>
            Last checked: {new Date(report.timestamp).toLocaleTimeString()}
          </span>
        </footer>
      )}
    </main>
  );
}
