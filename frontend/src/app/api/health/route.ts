import { NextResponse } from "next/server";
import type { BackendHealthReport, HealthCheckItem, HealthSummary } from "@/types/dsp";

const BACKEND_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function GET() {
  const checkedAt = new Date().toISOString();

  try {
    const response = await fetch(`${BACKEND_URL}/health`, {
      method: "GET",
      cache: "no-store",
      signal: AbortSignal.timeout(4000),
    });

    if (!response.ok) {
      const report: BackendHealthReport = {
        reachable: false,
        backendUrl: BACKEND_URL,
        status: "error",
        timestamp: checkedAt,
        summary: null,
        checks: [],
        connectionError: `Backend returned HTTP ${response.status} ${response.statusText} from ${BACKEND_URL}/health.`,
      };
      return NextResponse.json(report, { status: 200 });
    }

    const payload = (await response.json()) as {
      status?: string;
      timestamp?: string;
      summary?: HealthSummary;
      checks?: HealthCheckItem[];
    };

    const report: BackendHealthReport = {
      reachable: payload.status === "ok",
      backendUrl: BACKEND_URL,
      status: payload.status ?? "unknown",
      timestamp: payload.timestamp ?? checkedAt,
      summary: payload.summary ?? null,
      checks: Array.isArray(payload.checks) ? payload.checks : [],
      connectionError: null,
    };
    return NextResponse.json(report, { status: 200 });
  } catch (err) {
    const detail =
      err instanceof Error ? err.message : "Connection refused";
    const report: BackendHealthReport = {
      reachable: false,
      backendUrl: BACKEND_URL,
      status: "offline",
      timestamp: checkedAt,
      summary: null,
      checks: [],
      connectionError: `Cannot connect to FastAPI backend at ${BACKEND_URL} (${detail}).`,
    };
    return NextResponse.json(report, { status: 200 });
  }
}
