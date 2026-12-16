"use client";

import { useEffect, useRef, type ElementType, type ReactNode } from "react";

type Props = {
  children: ReactNode;
  as?: ElementType;
  variant?: "reveal" | "slide" | "glide";
  delay?: number;
  className?: string;
  /** Trigger when the parent comes into view (for items inside a sideways-scrolling row). */
  watchParent?: boolean;
};

/** Adds `.in` once the element scrolls into view (fires once). */
export default function Reveal({ children, as: Tag = "div", variant = "reveal", delay = 0, className = "", watchParent = false }: Props) {
  const ref = useRef<HTMLElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const io = new IntersectionObserver(
      ([e]) => {
        if (e.isIntersecting) {
          el.classList.add("in");
          io.disconnect();
        }
      },
      { threshold: 0.15 },
    );
    io.observe(watchParent && el.parentElement ? el.parentElement : el);
    return () => io.disconnect();
  }, [watchParent]);

  const cls = variant === "reveal" ? "reveal" : `reveal ${variant}`;
  return (
    <Tag ref={ref} className={`${cls} ${className}`} style={{ ["--d" as string]: `${delay}ms` }}>
      {children}
    </Tag>
  );
}
