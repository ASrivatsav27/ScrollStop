# Design Spec: Short-Form Video Agency Site

Reference studied: lorakfilms.com (Wix site, Dec 2026). This spec records **layout patterns, type scale, color roles and motion timing** only. Logos, copy, client names and footage from the reference are **not** reused. The build uses an original brand: **SCROLLSTOP STUDIO**.

---

## 1. Overall feel

- Dark, cinematic, video-first. Almost every section has looping, muted, autoplaying video.
- Pure black background, white text, one hot orange accent with a glow.
- Heavy, uppercase display headings; small, light body copy.
- Rounded video cards (about 16–20px radius) on black.
- Long single-page homepage (about 3,700px tall at desktop width).

## 2. Color tokens

| Role | Reference value | Our token |
|---|---|---|
| Background | `#000000` | `--bg: #000` |
| Text | `#FFFFFF` | `--fg: #fff` |
| Accent (buttons, active nav, footer block) | `rgb(255,103,0)` = `#FF6700` | `--accent: #FF6700` (same orange family; swap for your brand color) |
| Muted text | white at ~70% | `--muted: rgba(255,255,255,.7)` |
| Divider lines | thin orange/brown rule | `--rule: rgba(255,103,0,.35)` |
| Logo strip | white band | `--strip: #fff` |

Accent buttons have an **orange outer glow**: `box-shadow: 0 0 24px rgba(255,103,0,.6)`.

## 3. Typography

| Use | Reference | Our choice (free) |
|---|---|---|
| Hero title | Bold italic grotesk, ~41px+ rendered, uppercase | **Archivo Black**, italic via skew, 9–12vw |
| Section headings (H2) | Ultra-heavy sans, uppercase, ~52px | **Archivo Black**, 48–64px, uppercase |
| Service titles | Heavy sans, ~46px, sentence case | Archivo Black, 32–44px |
| Nav | Condensed heavy uppercase | **Barlow Condensed** 800, 18px, tracking 0.02em |
| Body | Light sans, ~15px | **Inter** / system sans 300–400, 15–16px |
| Card captions / handles | Monospace, small | **Space Mono**, 12px |
| Big service numerals | Stacked two-line digits ("0" over "1"), grey outline style | Archivo Black, 80px, grey `#555`, digits stacked |

## 4. Layout, section by section

### 4.1 Header (fixed)
- Fixed top, full width, about 80px tall, background black at ~60% with a slight blur.
- Logo wordmark left (distressed or condensed display type).
- Nav right: `HOME · PORTFOLIO · CASE STUDIES · CONTACT`, uppercase condensed heavy. The active item is orange.
- Hover: color transition `0.4s ease` to orange.
- Mobile: hamburger (two lines) that opens a full-screen overlay menu (`opacity/visibility 0.3s ease-in-out`).

### 4.2 Hero (100vh)
- Full-bleed background video: autoplay, muted, loop, `object-fit: cover`.
- Dark gradient overlay so the text reads.
- Centered huge italic uppercase brand name.
- Slow zoom on the video (`transform: scale(1.0→1.08)`, long ~23s linear). The reference shows a `23.2s linear` transform.

### 4.3 Positioning block ("By the best / For the best" pattern)
- Two columns. Left: a 2-line heavy uppercase statement, a short paragraph, and an orange glowing pill button (`ALL WORK`).
- Right: two tall rounded video cards side by side, slightly different widths (about 200px and 255px wide, 400px tall).
- Section is about 450px tall.

### 4.4 Work grid ("Our best work")
- Header row: H2 left, orange glowing button right.
- 4 vertical 9:16 reel cards in a row (about 206×407px), radius ~16px.
- Each card has an avatar circle plus @handle at the top (Space Mono, white), the project name at the bottom-center in monospace, and a music icon bottom-right. It looks like an Instagram Reel frame.
- Videos are muted and loop. **Play on hover** (desktop) and play when in view (mobile).
- Mobile: horizontal scroll-snap carousel.

### 4.5 Client/logo marquee
- White full-width strip (~70px) with grayscale logos scrolling infinitely left.
- Linear infinite marquee (~23s per loop).
- **Ours:** no fake client logos. We use a text marquee of services/platforms (REELS ✦ YOUTUBE SHORTS ✦ MOTION GRAPHICS ✦ BRAND FILMS ✦ ADS). Swap in real client logos once you have them.

### 4.6 Services
- H2 "OUR SERVICES".
- 3 stacked rows. Each row has big stacked numerals on the left ("0" above "1"), a heavy title to the right, and the paragraph below. A thin orange rule separates the rows.
- Ends with a wide video (about 886×306) in a thin white border frame.

### 4.7 Footer
- Orange background block (~370px) with background video behind it (blend/multiply). A giant distressed brand wordmark is centered, white with an orange/black shadow offset.
- Bottom bar (black): nav on the left, `© year BRAND` small in the center, email on the right in uppercase heavy.

## 5. Motion and transition catalog

Measured from the reference's computed styles:

| Name | Where | Property | Duration | Easing |
|---|---|---|---|---|
| **revealIn** | Section headings and blocks entering the viewport | clip/opacity + translateY | **1.2s** | `cubic-bezier(0.645, 0.045, 0.355, 1)` (easeInOutCubic) |
| **slideIn** | Cards and columns on scroll | transform | **0.8s** | `cubic-bezier(0.13, 0.78, 0.53, 0.92)` |
| **longGlide** | Large media/parallax settle | transform | **2.2s** | `cubic-bezier(0.14, 0.4, 0.09, 0.99)` |
| **heroZoom / marquee** | Hero video drift, logo strip | transform | **23.2s** | `linear`, infinite |
| **fade** | Overlays, captions | opacity | 0.4s | ease |
| **quickFadeOut** | Hover-out states | opacity | 0.2s | `cubic-bezier(0.12, 0, 0.39, 0)` (easeInSine) |
| **buttonHover** | Accent buttons | background-color, border-color | 0.4s | ease |
| **navHover** | Nav links | color | 0.4s | ease |
| **menuOverlay** | Mobile menu | all + visibility | 0.3s / 0.6s | ease-in-out |
| **tooltip/pop** | Small UI pops | transform 0.15s + opacity 0.3s | — | easeInSine / easeOutCubic `(0.61,1,0.88,1)` |

Implementation rules:
- Use one `IntersectionObserver` for reveals (threshold 0.15). Fire once per element.
- Stagger children by 80–120ms.
- Respect `prefers-reduced-motion`: turn off zoom, marquee and reveals.

## 6. Media rules
- All videos: `autoPlay muted loop playsInline preload="metadata"` with a poster image.
- Reel cards use 9:16 MP4s, 720×1280 and under 3MB each.
- Hero uses a 1080p MP4 under 8MB plus a WebM fallback.
- Footage for spec work comes from Pexels, Pixabay, Mixkit or Coverr and is edited by you. Label it "Spec / concept work".

## 7. Build stack
- Next.js (App Router) + TypeScript + Tailwind CSS.
- Fonts via `@fontsource` packages (self-hosted, no Google CDN).
- No animation library needed; CSS + IntersectionObserver.
- Content lives in `src/content/site.ts` so the name, services, reels and email can be edited in one place.
- `next.config` uses `output: "export"` so it deploys anywhere (Vercel, Netlify, GitHub Pages).
