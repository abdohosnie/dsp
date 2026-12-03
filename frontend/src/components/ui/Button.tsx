"use client";

import type { ButtonHTMLAttributes, ReactNode } from "react";

export type ButtonVariant = "primary" | "secondary" | "ghost" | "danger";
export type ButtonSize = "xs" | "sm" | "md";

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  loading?: boolean;
  fullWidth?: boolean;
  children: ReactNode;
}

const VARIANT_STYLES: Record<ButtonVariant, string> = {
  primary:
    "border border-white bg-white text-black hover:bg-neutral-200 hover:border-neutral-200 disabled:border-neutral-900 disabled:bg-neutral-900 disabled:text-neutral-500",
  secondary:
    "border border-neutral-800 bg-black text-neutral-200 hover:border-neutral-600 hover:text-white disabled:opacity-40",
  ghost:
    "border border-transparent bg-transparent text-neutral-400 hover:bg-neutral-900 hover:text-white disabled:opacity-40",
  danger:
    "border border-red-900/80 bg-red-950/40 text-red-300 hover:border-red-700 hover:text-red-200 disabled:opacity-40",
};

const SIZE_STYLES: Record<ButtonSize, string> = {
  xs: "rounded-lg px-2.5 py-1 text-[11px] gap-1.5",
  sm: "rounded-xl px-3 py-1.5 text-xs gap-1.5",
  md: "rounded-xl px-4 py-2.5 text-sm gap-2",
};

export function Button({
  variant = "secondary",
  size = "sm",
  loading = false,
  fullWidth = false,
  disabled,
  className = "",
  type = "button",
  children,
  ...rest
}: ButtonProps) {
  return (
    <button
      type={type}
      disabled={disabled || loading}
      suppressHydrationWarning
      className={[
        "inline-flex cursor-pointer items-center justify-center font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/40 disabled:cursor-not-allowed",
        VARIANT_STYLES[variant],
        SIZE_STYLES[size],
        fullWidth ? "w-full" : "",
        className,
      ].join(" ")}
      {...rest}
    >
      {loading && (
        <span
          aria-hidden="true"
          className={[
            "h-3.5 w-3.5 animate-spin rounded-full border-2",
            variant === "primary"
              ? "border-neutral-400 border-t-black"
              : "border-neutral-700 border-t-white",
          ].join(" ")}
        />
      )}
      {children}
    </button>
  );
}
