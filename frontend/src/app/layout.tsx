import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Single-Channel Speech Enhancement | DSP Studio",
  description:
    "University Digital Signal Processing project for single-channel background noise removal using from-scratch STFT, Spectral Subtraction, and Wiener Filtering.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className="dark h-full antialiased"
      suppressHydrationWarning
    >
      <body
        suppressHydrationWarning
        className="min-h-full overflow-x-hidden bg-black font-sans text-white selection:bg-white selection:text-black"
      >
        {children}
      </body>
    </html>
  );
}
