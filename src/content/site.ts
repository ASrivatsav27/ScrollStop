// Edit everything about the agency here.
// Videos live in /public/videos. Set `src` to "/videos/your-file.mp4".
// An empty `src` shows an animated placeholder instead.

export const site = {
  name: "SCROLLSTOP STUDIO",
  initial: "S",
  tagline: "Short-form content & motion for brands that move fast",
  email: "scrollstop009@gmail.com",
  phones: ["9966745860", "9989916427"],
  instagram: "@scrollstop.studio",

  heroVideo: { src: "/videos/hero.mp4", poster: "" },

  intro: {
    lines: ["CUT SHARP", "STAY SEEN"],
    body:
      "ScrollStop Studio is a video editing, motion graphics and marketing studio. We turn raw footage and rough ideas into reels, ads and brand films that stop the scroll — and handle the marketing that gets them seen.",
    sideVideos: [
      { src: "/videos/stylz-style-preview.mp4", label: "Stylz ad" },
      { src: "/videos/ig-food-preview.mp4", label: "Food app promo" },
    ],
  },

  // Concept projects for fictional brands — labelled as such on the site.
  work: [
    { handle: "@ironworks.club", title: "gym launch ad", src: "/videos/ironworks.mp4", hue: 350 },
    { handle: "@volt.runners", title: "sneaker drop", src: "/videos/volt.mp4", hue: 200 },
    { handle: "@founders.tape", title: "podcast clip", src: "/videos/founders.mp4", hue: 280 },
    { handle: "@stylz", title: "stylz · style match ad", featured: true, src: "/videos/stylz-style-preview.mp4", full: "/videos/stylz-style.mp4", hue: 290 },
    { handle: "@stylz", title: "stylz · returns report ad", featured: true, src: "/videos/stylz-returns.mp4", hue: 30 },
    { handle: "reel", title: "iphone tips · talking head", featured: true, src: "/videos/ig-tips-preview.mp4", full: "/videos/ig-tips.mp4", hue: 200 },
    { handle: "reel", title: "ad tracking · motion explainer", featured: true, src: "/videos/ig-explainer-preview.mp4", full: "/videos/ig-explainer.mp4", hue: 190 },
    { handle: "reel", title: "fitness app · ui promo", featured: true, src: "/videos/ig-fitness.mp4", hue: 220 },
    { handle: "reel", title: "food app · ui promo", featured: true, src: "/videos/ig-food-preview.mp4", full: "/videos/ig-food.mp4", hue: 140 },
  ],

  marquee: [
    "INSTAGRAM REELS",
    "YOUTUBE SHORTS",
    "MOTION GRAPHICS",
    "BRAND FILMS",
    "PAID ADS",
    "PODCAST CLIPS",
    "LOGO ANIMATION",
    "SEO",
    "SOCIAL MEDIA",
  ],

  services: [
    {
      title: "Video Editing & Motion Graphics",
      body:
        "Reels, Shorts, ads and brand films cut for the first three seconds and the last frame, plus motion graphics that make a brand look bigger than its budget.",
      items: ["Short-form reels", "Talking-head edits", "Podcast clips", "Product & app promos", "Logo animation", "Animated explainers", "Kinetic type", "Colour grading"],
    },
    {
      title: "Marketing Services",
      body:
        "Everything around the video that gets it seen: search, ads, promotions and a steady feed of posts that sound like your brand.",
      items: ["SEO", "Paid ads (Meta, Google, YouTube)", "Promos & launch campaigns", "Captions & hooks", "Social media posts", "Content calendars"],
    },
  ],
  zeroBudget: {
    title: "Grow with ads",
    body: "Marketing that gets your brand in front of the right people and keeps them coming back.",
    items: [
      { name: "Paid ads management", note: "Meta, Google and YouTube campaigns set up, run and optimised" },
      { name: "Social media management", note: "Posting, scheduling and a monthly content calendar" },
      { name: "Copywriting", note: "Captions, hooks, bios, scripts and landing-page copy" },
      { name: "Organic SEO", note: "On-page fixes, keywords and blog content" },
      { name: "Google Business Profile", note: "Setup, photos, posts and review replies for local reach" },
      { name: "Graphic design", note: "Carousels, thumbnails, story templates and brand kits" },
      { name: "Community management", note: "Replying to comments and DMs to keep engagement up" },
      { name: "Creator & collab outreach", note: "Finding creators and brands for free collabs and shoutouts" },
    ],
  },
  footageCredit: "Footage: Mixkit and Pexels (free licences). Edits, grading and motion by ScrollStop Studio.",
  servicesVideo: { src: "/videos/logo.mp4" },
  footerVideo: { src: "/videos/hero.mp4" },

  nav: [
    { label: "HOME", href: "#home" },
    { label: "PORTFOLIO", href: "#work" },
    { label: "SERVICES", href: "#services" },
    { label: "CONTACT", href: "#contact" },
  ],
};
