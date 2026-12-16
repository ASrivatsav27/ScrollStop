"use client";

import { useEffect, useState } from "react";
import Media, { posterFor } from "./Media";

type Props = { src: string; full?: string; title: string; hue?: number };

/** Featured reel: lazy preview loop on the card, full video with sound in a lightbox on click. */
export default function FeaturedCard({ src, full, title, hue }: Props) {
  const [open, setOpen] = useState(false);
  const [name, kind] = title.split(" · ");

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    document.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = "";
    };
  }, [open]);

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        aria-label={`Play ${title}`}
        className="group relative block aspect-[9/16] w-[78vw] cursor-pointer overflow-hidden rounded-3xl border border-white/10 bg-neutral-900 text-left shadow-[0_0_60px_rgba(255,103,0,0.12)] transition-shadow duration-[400ms] hover:shadow-[0_0_80px_rgba(255,103,0,0.35)] sm:w-full"
      >
        <Media
          src={src}
          hue={hue}
          label={title}
          className="absolute inset-0 h-full w-full transition-transform duration-[800ms] ease-[var(--ease-slide)] group-hover:scale-[1.03]"
        />
        <span className="absolute top-4 left-4 rounded-full bg-accent px-3 py-1 font-display text-[10px] tracking-wider text-white">
          FEATURED
        </span>
        <span className="absolute right-4 bottom-4 rounded-full bg-black/60 px-3 py-1.5 font-mono text-[10px] tracking-wider text-white opacity-0 backdrop-blur-sm transition-opacity duration-300 group-hover:opacity-100">
          ▶ WATCH FULL
        </span>
      </button>
      <div className="mt-4 flex items-center justify-between gap-3">
        <p className="font-display text-lg uppercase md:text-xl">{name}</p>
        <p className="font-mono text-[11px] tracking-wider text-white/60 uppercase">{kind}</p>
      </div>

      {open && (
        <div
          className="fixed inset-0 z-[70] flex items-center justify-center bg-black/90 p-4 backdrop-blur-sm"
          onClick={() => setOpen(false)}
          role="dialog"
          aria-modal="true"
          aria-label={title}
        >
          <video
            className="max-h-[90svh] w-auto max-w-full rounded-2xl"
            src={full || src}
            poster={posterFor(full || src)}
            controls
            autoPlay
            playsInline
            onClick={(e) => e.stopPropagation()}
          />
          <button
            className="absolute top-5 right-6 font-cond text-3xl font-extrabold text-white hover:text-accent"
            aria-label="Close"
            onClick={() => setOpen(false)}
          >
            ✕
          </button>
        </div>
      )}
    </>
  );
}
