# SCROLLSTOP STUDIO: agency portfolio site

Next.js (App Router) + Tailwind CSS. A dark, video-first one-page site for a video editing / motion graphics agency. The layout and transitions follow `DESIGN-SPEC.md`.

## Run it

```bash
npm install
npm run dev        # http://localhost:3000
npm run build      # static export goes to /out
```

## Make it yours

Everything editable is in **`src/content/site.ts`**: agency name, tagline, email, services, reel cards and nav.

**Add your videos:**
1. Put MP4 files in `public/videos/` (reels 720×1280, under 3MB; hero 1080p, under 8MB).
2. Set the `src` fields in `site.ts`, e.g. `src: "/videos/cafe-reel.mp4"`.
3. Until a `src` is set, an animated color placeholder shows instead. The included reels are edits of free Mixkit and Pexels footage for fictional concept brands. `video-source/edit.py` is the editing script (cuts, grade, titles, captions, end cards, beat); `video-source/render.py` makes the logo reveal.

**Change the accent color:** `--color-accent` in `src/app/globals.css`.

## Where things live

| File | What |
|---|---|
| `src/app/page.tsx` | All sections: hero, intro, work grid, marquee, services, footer |
| `src/components/Header.tsx` | Fixed header, active-section highlight, mobile menu |
| `src/components/Reveal.tsx` | Scroll reveal (IntersectionObserver, fires once) |
| `src/components/Media.tsx` | Looping video, play-on-hover, or placeholder |
| `src/app/globals.css` | Color tokens, easing curves, keyframes |

## Deploy

Push to GitHub and import it on Vercel or Netlify. Or upload the `/out` folder to any static host.

Keep the "Concept" labels on these pieces until you have real client work.
