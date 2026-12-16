"use client";

import { useEffect, useState } from "react";
import { site } from "@/content/site";

export default function Header() {
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState("#home");

  // Highlight the nav item for the section in view.
  useEffect(() => {
    const ids = site.nav.map((n) => n.href.slice(1));
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => e.isIntersecting && setActive(`#${e.target.id}`));
      },
      { rootMargin: "-45% 0px -50% 0px" },
    );
    ids.forEach((id) => {
      const el = document.getElementById(id);
      if (el) io.observe(el);
    });
    return () => io.disconnect();
  }, []);

  useEffect(() => {
    document.body.style.overflow = open ? "hidden" : "";
  }, [open]);

  return (
    <>
      <header className="fixed inset-x-0 top-0 z-50 bg-black/60 backdrop-blur-md">
        <div className="mx-auto flex h-20 max-w-[1400px] items-center justify-between px-5 md:px-10">
          <a href="#home" className="wordmark text-xl md:text-2xl" aria-label={site.name}>
            {site.name}
          </a>

          <nav className="hidden gap-7 md:flex">
            {site.nav.map((n) => (
              <a
                key={n.href}
                href={n.href}
                className={`font-cond text-lg font-extrabold tracking-wide transition-colors duration-[400ms] ease-in-out hover:text-accent ${
                  active === n.href ? "text-accent" : "text-white"
                }`}
              >
                {n.label}
              </a>
            ))}
          </nav>

          <button
            className="flex h-10 w-10 flex-col items-center justify-center gap-2 md:hidden"
            aria-label="Open menu"
            onClick={() => setOpen(true)}
          >
            <span className="h-[2px] w-7 bg-white" />
            <span className="h-[2px] w-7 bg-white" />
          </button>
        </div>
      </header>

      {/* Mobile overlay: opacity/visibility 0.3s ease-in-out */}
      <div
        className={`fixed inset-0 z-[60] flex flex-col items-center justify-center gap-8 bg-black transition-[opacity,visibility] duration-300 ease-in-out md:hidden ${
          open ? "visible opacity-100" : "invisible opacity-0"
        }`}
      >
        <button className="absolute right-6 top-6 font-cond text-3xl font-extrabold" aria-label="Close menu" onClick={() => setOpen(false)}>
          ✕
        </button>
        {site.nav.map((n, i) => (
          <a
            key={n.href}
            href={n.href}
            onClick={() => setOpen(false)}
            className={`font-display text-4xl transition-all duration-[600ms] ease-in-out hover:text-accent ${
              open ? "translate-y-0 opacity-100" : "translate-y-6 opacity-0"
            }`}
            style={{ transitionDelay: open ? `${100 + i * 80}ms` : "0ms" }}
          >
            {n.label}
          </a>
        ))}
      </div>
    </>
  );
}
