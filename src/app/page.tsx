import Header from "@/components/Header";
import Media from "@/components/Media";
import Reveal from "@/components/Reveal";
import FeaturedCard from "@/components/FeaturedCard";
import { site } from "@/content/site";

function AccentButton({ href, children }: { href: string; children: React.ReactNode }) {
  return (
    <a
      href={href}
      className="btn-accent inline-block rounded-xl border-2 border-accent px-8 py-3 font-display text-sm tracking-wide text-white"
    >
      {children}
    </a>
  );
}

export default function Home() {
  const year = new Date().getFullYear();

  return (
    <>
      <Header />
      <main>
        {/* ---------------- HERO ---------------- */}
        <section id="home" className="relative h-[100svh] overflow-hidden">
          <div className="hero-zoom absolute inset-0">
            <Media src={site.heroVideo.src} poster={site.heroVideo.poster || undefined} hue={18} eager className="h-full w-full" />
          </div>
          <div className="absolute inset-0 bg-gradient-to-b from-black/50 via-black/20 to-black" />
          <div className="relative flex h-full flex-col items-center justify-center px-5 text-center">
            <Reveal>
              <h1 className="font-display text-[12vw] leading-none italic -skew-x-6 md:text-[8.5vw]">
                {site.name.split(" ")[0]}
                <span className="mt-2 block text-[0.32em] tracking-[0.4em] not-italic">{site.name.split(" ")[1]}</span>
              </h1>
            </Reveal>
            <Reveal delay={250}>
              <p className="mt-5 font-mono text-xs tracking-[0.25em] text-white/70 uppercase md:text-sm">{site.tagline}</p>
            </Reveal>
          </div>
          <div className="absolute bottom-8 left-1/2 -translate-x-1/2 font-mono text-[10px] tracking-[0.3em] text-white/50">SCROLL ↓</div>
        </section>

        {/* ---------------- INTRO ---------------- */}
        <section className="mx-auto grid max-w-[1400px] items-center gap-10 px-5 py-20 md:grid-cols-2 md:px-10 md:py-28">
          <div>
            <Reveal>
              <h2 className="font-display text-5xl leading-[0.95] md:text-6xl">
                {site.intro.lines[0]}
                <br />
                {site.intro.lines[1]}
              </h2>
            </Reveal>
            <Reveal delay={150}>
              <p className="mt-6 max-w-md text-[15px] leading-relaxed font-light text-muted">{site.intro.body}</p>
            </Reveal>
            <Reveal delay={300} className="mt-8">
              <AccentButton href="#work">ALL WORK</AccentButton>
            </Reveal>
          </div>
          <div className="flex justify-center gap-4 md:justify-end">
            {site.intro.sideVideos.map((v, i) => (
              <Reveal key={i} variant="slide" delay={i * 120}>
                <Media
                  src={v.src}
                  label={v.label}
                  hue={i ? 200 : 25}
                  className={`h-[340px] rounded-2xl md:h-[400px] ${i ? "w-[170px] md:w-[255px]" : "w-[140px] md:w-[200px]"}`}
                />
              </Reveal>
            ))}
          </div>
        </section>

        {/* ---------------- FEATURED WORK ---------------- */}
        <section id="work" className="mx-auto max-w-[1400px] px-5 pb-20 md:px-10">
          <div className="mb-10 flex flex-wrap items-end justify-between gap-5">
            <div>
              <Reveal>
                <span className="inline-block rounded-full border border-accent px-3 py-1 font-mono text-[11px] tracking-wider text-accent uppercase">
                  Real projects
                </span>
              </Reveal>
              <Reveal delay={80}>
                <h2 className="mt-4 font-display text-5xl md:text-7xl">FEATURED WORK</h2>
              </Reveal>
            </div>
            <Reveal delay={150}>
              <AccentButton href="#contact">START A PROJECT</AccentButton>
            </Reveal>
          </div>

          <p className="mb-3 font-mono text-[11px] tracking-wider text-white/50 uppercase sm:hidden">Swipe →</p>
          <div className="-mx-5 flex snap-x snap-mandatory scroll-px-5 gap-5 overflow-x-auto px-5 pb-4 sm:mx-0 sm:grid sm:grid-cols-2 sm:overflow-visible sm:px-0 lg:grid-cols-3 lg:gap-8">
            {site.work.filter((w) => w.featured).map((w, i) => (
              <Reveal key={w.title} variant="slide" delay={(i % 3) * 110} watchParent className="shrink-0 snap-start">
                <FeaturedCard src={w.src} full={"full" in w ? (w.full as string) : undefined} title={w.title} hue={w.hue} />
              </Reveal>
            ))}
          </div>
        </section>

        {/* ---------------- CONCEPT REELS ---------------- */}
        <section id="concepts" className="mx-auto max-w-[1400px] px-5 pb-16 md:px-10">
          <Reveal>
            <h2 className="font-display text-3xl md:text-4xl">CONCEPT REELS</h2>
          </Reveal>
          <Reveal delay={80}>
            <p className="mt-2 mb-6 font-mono text-[11px] text-white/50">Spec edits for fictional brands, made from free stock footage.</p>
          </Reveal>
          <p className="mb-3 font-mono text-[11px] tracking-wider text-white/50 uppercase md:hidden">Swipe →</p>
          <div className="-mx-5 flex snap-x snap-mandatory scroll-px-5 gap-4 overflow-x-auto px-5 pb-4 md:mx-0 md:grid md:grid-cols-3 md:overflow-visible md:px-0">
            {site.work.filter((w) => !w.featured).map((w, i) => (
              <Reveal key={w.title} variant="slide" delay={i * 90} watchParent className="shrink-0 snap-start">
                <article className="group relative aspect-[9/16] w-[56vw] overflow-hidden rounded-2xl bg-neutral-900 sm:w-[36vw] md:w-auto">
                  <Media
                    src={w.src}
                    hue={w.hue}
                    play="hover"
                    className="absolute inset-0 h-full w-full transition-transform duration-[800ms] ease-[var(--ease-slide)] group-hover:scale-105"
                  />
                  <span className="absolute inset-0 grid place-items-center opacity-100 transition-opacity duration-200 ease-[var(--ease-in-sine)] group-hover:opacity-0">
                    <span className="grid h-12 w-12 place-items-center rounded-full border border-white/60 bg-black/30 backdrop-blur-sm">▶</span>
                  </span>
                </article>
                <p className="mt-3 text-center font-mono text-xs text-white/70">{w.title}</p>
              </Reveal>
            ))}
          </div>
        </section>

        {/* ---------------- MARQUEE ---------------- */}
        <div className="overflow-hidden bg-white py-5 text-black" aria-hidden>
          <div className="marquee-track flex w-max">
            {[0, 1].map((k) => (
              <div key={k} className="flex shrink-0 items-center">
                {site.marquee.map((m) => (
                  <span key={m + k} className="flex items-center px-6 font-display text-xl whitespace-nowrap md:text-2xl">
                    {m}
                    <span className="ml-12 text-accent">✦</span>
                  </span>
                ))}
              </div>
            ))}
          </div>
        </div>

        {/* ---------------- SERVICES ---------------- */}
        <section id="services" className="mx-auto max-w-[1400px] px-5 py-20 md:px-10 md:py-28">
          <Reveal>
            <h2 className="mb-12 font-display text-5xl md:text-6xl">OUR SERVICES</h2>
          </Reveal>
          <div className="grid gap-6 md:grid-cols-2">
            {site.services.map((s, i) => (
              <Reveal key={s.title} variant="slide" delay={i * 120}>
                <div className="h-full rounded-3xl border border-white/10 bg-white/[0.03] p-7 transition-colors duration-[400ms] hover:border-accent md:p-10">
                  <h3 className="font-display text-3xl leading-tight md:text-[40px]">{s.title}</h3>
                  <p className="mt-4 max-w-xl text-[15px] leading-relaxed font-light text-muted">{s.body}</p>
                  <ul className="mt-7 flex flex-wrap gap-2">
                    {s.items.map((it) => (
                      <li key={it} className="rounded-full border border-white/15 px-3.5 py-1.5 text-sm">
                        {it}
                      </li>
                    ))}
                  </ul>
                </div>
              </Reveal>
            ))}
          </div>

          <div className="mt-20">
            <Reveal>
              <span className="inline-block rounded-full border border-accent px-3 py-1 font-mono text-[11px] tracking-wider text-accent uppercase">
                Growth
              </span>
            </Reveal>
            <Reveal delay={80}>
              <h3 className="mt-4 font-display text-4xl md:text-5xl">{site.zeroBudget.title.toUpperCase()}</h3>
            </Reveal>
            <Reveal delay={140}>
              <p className="mt-3 max-w-xl text-[15px] font-light text-muted">{site.zeroBudget.body}</p>
            </Reveal>
            <div className="mt-10 grid gap-x-10 sm:grid-cols-2 lg:grid-cols-4">
              {site.zeroBudget.items.map((it, i) => (
                <Reveal key={it.name} delay={(i % 4) * 80} className="border-t border-rule py-5">
                  <div>
                    <p className="font-cond text-2xl font-extrabold tracking-wide uppercase">{it.name}</p>
                    <p className="mt-1 text-sm font-light text-muted">{it.note}</p>
                  </div>
                </Reveal>
              ))}
            </div>
          </div>

          <Reveal variant="glide" className="mt-20 overflow-hidden border-2 border-white/80">
            <Media src={site.servicesVideo.src} hue={30} label="Showreel" className="aspect-[886/306] w-full" />
          </Reveal>
        </section>

        {/* ---------------- FOOTER ---------------- */}
        <footer id="contact">
          <div className="relative overflow-hidden bg-accent">
            <div className="absolute inset-0 opacity-40 mix-blend-multiply">
              <Media src={site.footerVideo.src} hue={20} className="h-full w-full" />
            </div>
            <div className="relative flex flex-col items-center justify-center px-5 py-20 text-center md:py-28">
              <Reveal variant="glide">
                <p className="wordmark text-[13vw] leading-[0.9] text-white [text-shadow:6px_6px_0_#000] md:text-[9.5vw]">
                  {site.name.split(" ")[0]}
                  <span className="block text-[0.45em] tracking-[0.3em]">{site.name.split(" ")[1]}</span>
                </p>
              </Reveal>
              <Reveal delay={200}>
                <a
                  href={`mailto:${site.email}`}
                  className="mt-8 inline-block rounded-xl bg-black px-8 py-3 font-display text-sm tracking-wide transition-colors duration-[400ms] hover:bg-white hover:text-black"
                >
                  LET&apos;S WORK TOGETHER →
                </a>
              </Reveal>
              <Reveal delay={300}>
                <div className="mt-8 flex flex-col items-center gap-2">
                  <p className="font-mono text-xs tracking-[0.25em] text-black/70 uppercase">Call or WhatsApp</p>
                  <div className="flex flex-wrap justify-center gap-3">
                    {site.phones.map((ph) => (
                      <a
                        key={ph}
                        href={`tel:+91${ph}`}
                        className="rounded-xl border-2 border-black px-5 py-2 font-display text-lg tracking-wide text-black transition-colors duration-[400ms] hover:bg-black hover:text-white md:text-xl"
                      >
                        +91 {ph.slice(0, 5)} {ph.slice(5)}
                      </a>
                    ))}
                  </div>
                </div>
              </Reveal>
            </div>
          </div>
          <div className="flex flex-col items-center justify-between gap-4 bg-black px-5 py-5 md:flex-row md:px-10">
            <nav className="flex gap-5">
              {site.nav.map((n, i) => (
                <a
                  key={n.href}
                  href={n.href}
                  className={`font-cond text-base font-extrabold transition-colors duration-[400ms] hover:text-accent ${i === 0 ? "text-accent" : ""}`}
                >
                  {n.label}
                </a>
              ))}
            </nav>
            <p className="font-mono text-[10px] tracking-widest text-white/60">
              © {year} {site.name}. ALL RIGHTS RESERVED.
            </p>
            <div className="flex flex-col items-center gap-1 md:items-end">
              <a href={`mailto:${site.email}`} className="font-display text-sm transition-colors duration-[400ms] hover:text-accent">
                {site.email}
              </a>
              <p className="font-mono text-[11px] text-white/70">
                {site.phones.map((ph) => `+91 ${ph.slice(0, 5)} ${ph.slice(5)}`).join("  ·  ")}
              </p>
            </div>
          </div>
        </footer>
      </main>
    </>
  );
}
