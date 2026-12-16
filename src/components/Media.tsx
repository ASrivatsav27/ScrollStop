"use client";

import { useEffect, useRef, useState } from "react";

type Props = {
  src?: string;
  poster?: string;
  hue?: number;
  label?: string;
  className?: string;
  /** "auto" plays while on screen; "hover" plays on hover (desktop) or when in view (touch). */
  play?: "auto" | "hover";
  /** Load immediately instead of waiting to scroll near (use for the first screen). */
  eager?: boolean;
};

/** Poster for /videos/x.mp4 is /posters/x.jpg (made by `npm run posters`). */
export function posterFor(src?: string) {
  return src ? src.replace("/videos/", "/posters/").replace(/\.mp4$/, ".jpg") : undefined;
}

/**
 * Lazy looping video: the file is only requested when it comes within ~600px of the
 * screen, plays while visible, and pauses when it scrolls away. A still poster shows
 * until then. With no src, an animated placeholder is shown instead.
 */
export default function Media({ src, poster, hue = 22, label, className = "", play = "auto", eager = false }: Props) {
  const ref = useRef<HTMLVideoElement>(null);
  const [near, setNear] = useState(eager);
  const still = poster || posterFor(src);

  useEffect(() => {
    const v = ref.current;
    if (!v || !src) return;
    const touch = window.matchMedia("(hover: none)").matches;
    const shouldAutoplay = play === "auto" || touch;

    // 1) start loading when close to the viewport
    const loader = new IntersectionObserver(
      ([e]) => {
        if (e.isIntersecting) {
          setNear(true);
          loader.disconnect();
        }
      },
      { rootMargin: "600px 0px" },
    );
    if (!eager) loader.observe(v);

    // 2) play only while actually visible
    const player = new IntersectionObserver(
      ([e]) => {
        if (!shouldAutoplay) return;
        if (e.isIntersecting) v.play().catch(() => {});
        else v.pause();
      },
      { threshold: 0.25 },
    );
    player.observe(v);

    return () => {
      loader.disconnect();
      player.disconnect();
    };
  }, [src, play, eager]);

  if (!src) {
    return (
      <div
        className={`placeholder-media grain relative overflow-hidden ${className}`}
        style={{
          backgroundImage: `linear-gradient(135deg, hsl(${hue} 90% 12%), hsl(${hue + 25} 85% 38%), hsl(${hue - 20} 70% 8%), hsl(${hue} 95% 50%))`,
        }}
      >
        {label && (
          <span className="absolute inset-x-0 top-1/2 -translate-y-1/2 text-center font-mono text-[11px] tracking-widest text-white/60 uppercase">
            {label}
          </span>
        )}
      </div>
    );
  }

  return (
    <video
      ref={ref}
      className={`bg-neutral-900 object-cover ${className}`}
      src={near ? src : undefined}
      poster={still}
      muted
      loop
      playsInline
      preload={near ? "metadata" : "none"}
      aria-label={label}
      onMouseEnter={play === "hover" ? (e) => near && e.currentTarget.play().catch(() => {}) : undefined}
      onMouseLeave={play === "hover" ? (e) => e.currentTarget.pause() : undefined}
    />
  );
}
