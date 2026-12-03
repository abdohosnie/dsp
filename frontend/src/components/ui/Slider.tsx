"use client";

import { useRef, useState } from "react";

export interface SliderProps {
  id?: string;
  value: number | undefined;
  onChange: (value: number) => void;
  min: number;
  max: number;
  step?: number;
  decimals?: number;
  disabled?: boolean;
  ariaLabel?: string;
}

export function Slider({
  id,
  value,
  onChange,
  min,
  max,
  step = 0.01,
  decimals = 2,
  disabled = false,
  ariaLabel,
}: SliderProps) {
  const trackRef = useRef<HTMLDivElement | null>(null);
  const [isDragging, setIsDragging] = useState(false);

  const isSet = value !== undefined;
  const clamped = isSet ? Math.min(max, Math.max(min, value)) : min;
  const pct = max > min ? ((clamped - min) / (max - min)) * 100 : 0;

  const snapValue = (raw: number): number => {
    const snapped = Math.round((raw - min) / step) * step + min;
    const bounded = Math.min(max, Math.max(min, snapped));
    const factor = 10 ** decimals;
    return Math.round(bounded * factor) / factor;
  };

  const updateFromClientX = (clientX: number) => {
    const track = trackRef.current;
    if (!track || disabled) return;
    const rect = track.getBoundingClientRect();
    if (rect.width <= 0) return;
    const ratio = Math.min(1, Math.max(0, (clientX - rect.left) / rect.width));
    onChange(snapValue(min + ratio * (max - min)));
  };

  return (
    <div
      id={id}
      ref={trackRef}
      role="slider"
      tabIndex={disabled ? -1 : 0}
      aria-label={ariaLabel}
      aria-valuemin={min}
      aria-valuemax={max}
      aria-valuenow={isSet ? clamped : undefined}
      aria-disabled={disabled}
      onPointerDown={(e) => {
        if (disabled) return;
        e.currentTarget.setPointerCapture(e.pointerId);
        setIsDragging(true);
        updateFromClientX(e.clientX);
      }}
      onPointerMove={(e) => {
        if (!isDragging || disabled) return;
        updateFromClientX(e.clientX);
      }}
      onPointerUp={(e) => {
        if (e.currentTarget.hasPointerCapture(e.pointerId)) {
          e.currentTarget.releasePointerCapture(e.pointerId);
        }
        setIsDragging(false);
      }}
      onPointerCancel={() => setIsDragging(false)}
      onKeyDown={(e) => {
        if (disabled) return;
        const current = isSet ? clamped : min;
        if (e.key === "ArrowRight" || e.key === "ArrowUp") {
          e.preventDefault();
          onChange(snapValue(current + step));
        } else if (e.key === "ArrowLeft" || e.key === "ArrowDown") {
          e.preventDefault();
          onChange(snapValue(current - step));
        } else if (e.key === "Home") {
          e.preventDefault();
          onChange(min);
        } else if (e.key === "End") {
          e.preventDefault();
          onChange(max);
        }
      }}
      className={[
        "group relative flex h-5 w-full touch-none select-none items-center focus-visible:outline-none",
        disabled ? "cursor-not-allowed opacity-40" : "cursor-pointer",
      ].join(" ")}
    >
      {/* Background Rail */}
      <div className="relative h-1.5 w-full overflow-hidden rounded-full bg-neutral-800">
        {/* Active Filled Bar */}
        <div
          className={[
            "h-full rounded-full transition-[background-color]",
            isSet ? "bg-white" : "bg-neutral-700",
          ].join(" ")}
          style={{ width: `${isSet ? pct : 0}%` }}
        />
      </div>

      {/* Custom Thumb */}
      <div
        style={{ left: `${isSet ? pct : 0}%` }}
        className={[
          "pointer-events-none absolute top-1/2 h-3.5 w-3.5 -translate-x-1/2 -translate-y-1/2 rounded-full border transition-transform",
          isSet
            ? "border-black bg-white shadow-[0_0_0_1px_rgba(255,255,255,0.4)]"
            : "border-neutral-600 bg-neutral-900",
          isDragging
            ? "scale-125 ring-4 ring-white/20"
            : "group-hover:scale-110 group-focus-visible:ring-4 group-focus-visible:ring-white/25",
        ].join(" ")}
      />
    </div>
  );
}
