# Akshar Clinic — 1:1 static replica

A pixel/behaviour faithful copy of **https://aksharclinic.vercel.app/**
(“Akshar Hair Transplant & Skin Treatment in Surat”), rebuilt as a fully
**self-contained static site** — no build step, no server-side code.

```
.                        (repo root = web root: index.html resolves to /)
├── index.html      # the page (markup byte-identical to the original, see below)
├── css/            # bootstrap, swiper, font-awesome, animate, magnific-popup,
│                   # twentytwenty (before/after slider), mousecursor, custom.css
│                   # + fonts.css  (self-hosted Plus Jakarta Sans @font-face)
├── fonts/          # Plus Jakarta Sans woff2 subsets (was loaded from Google Fonts)
├── js/             # jQuery 3.7.1, bootstrap, swiper, wow, gsap + ScrollTrigger +
│                   # SplitText, counterup, slicknav, YTPlayer, twentytwenty,
│                   # magnific-popup, parallaxie, validator, magiccursor, function.js
├── images/         # logos, icons, hero/about/expertise/testimonial/transformation art
│   └── ext/        # images the original hot-links from other domains (see below)
├── webfonts/       # Font Awesome 6 solid + brands
└── tools/
    └── build.py    # re-syncs the replica from the live site (see below)
```

## Run it

Any static file server works. From this folder:

```bash
python3 -m http.server 8000 --bind 0.0.0.0
# → http://localhost:8000/
# or: npx serve .
```

Deployment targets that only need static files: Vercel, Netlify, GitHub Pages,
`nginx`/`Caddy` root, or `npx serve`.

## What is identical

* The markup: `index.html` is the **verbatim** HTML the live server returns,
  except for the asset-path rewrites listed under “Localisation” below.
  Text-content comparison (tags stripped, whitespace normalised) is identical,
  7,981 characters on both sides.
* All stylesheets, scripts and the site’s own images/fonts are the original
  files, not re-implementations — so the hero Swiper slider, GSAP
  letter-by-letter heading animation, WOW scroll reveals, counter-up stats,
  before/after (twentytwenty) drag comparison, FAQ/how-it-works accordions,
  Bootstrap dropdown + slicknav mobile menu, custom mouse cursor, lightbox
  videos, parallax backgrounds, sticky header and appointment form validation
  all behave exactly as on the source site.
* Sections, in source order: sticky header + mega nav (About / Our Doctor /
  Hair Transplant / Hair Loss / Graft Calculator / Results / Resources /
  Contact + “Book an Appointment”), hero slider (female & male slides),
  help/hours CTA box, About Us with counters (3000+ / 10000+), Services
  (Implanter, High Density, FUE, Hairline), Why Choose Akshar (Expert
  Surgeons / Latest Hair Restoration Technology / 4+ ABHRS Certified Doctors),
  Meet Dr. Akshar + credentials, video gallery (6 YouTube embeds), How It Works
  (3 steps), Testimonials slider, See the Transformation (before/after),
  FAQs, Latest News, Appointment booking form (with reason-for-visit select),
  footer with contact details/socials, floating WhatsApp button and the
  GTranslate language float widget.

## Localisation (the only edits made)

| original reference | local copy | why |
| --- | --- | --- |
| `https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans…` | `css/fonts.css` + `fonts/*.woff2` | font is served from the replica, so the page renders offline/inside sandboxes |
| 7 hot-linked images that do load (`eugenixhairsciences.com`, `5.imimg.com`, `hairfreehairgrow.com`, `travelmedi.com`, `forhair.com`, `blog.subhashgoyal.in`, `t4.ftcdn.net`) | `images/ext/*` — byte-copies of those exact files | the source page borrows them from third-party sites; storing them locally stops them from breaking |
| 4 hot-linked images that are **already broken on the live site** (`ahrsindia.org/…/womens.jpg`, `cozmoderm.com/…/hair-transplant.jpg`, ` aksharclinic.com/…/Untitleddesign.jpeg`, `neofollics.com/…/haaruitval-mannen_*.webp`) | `images/ext/womens-badge.jpg`, `hero-male.jpg`, `high-density.jpg`, `news-hairloss.jpg` — visually similar stand-ins | nothing on the internet serves those URLs any more, so the replica shows a real photo instead of a broken-image icon |

Still remote on purpose (same as the original): 6 `youtube.com/embed`
iframes, `cdn.gtranslate.net/widgets/latest/float.js` (language switcher),
`demo.awaikenthemes.com/assets/js/theme-panel.js`, and the `og:image` /
`favicon` URLs inside `<meta>` tags.

## Known faithful bugs

These are quirks of the source site that were **deliberately kept**, not copy
mistakes. Each has a one-line fix if you want the cleaned-up version:

1. Four images are broken on the live site (dead hot-links) and appear as
   empty/broken frames: `ahrsindia.org/blog/img/womens.jpg` (404),
   `neofollics.com/…/haaruitval-mannen_*.webp` (404),
   `cozmoderm.com/…/hair-transplant.jpg` (403),
   `https:// aksharclinic.com/…/Untitleddesign.jpeg` (note the stray space in
   the URL). In this replica they are replaced with locally stored substitute
   photos so nothing renders broken.
2. All nav links point at `#` — the source site is a single page with no
   sub-pages, so About / Hair Transplant / Hair Loss / etc. dropdowns go nowhere.
3. `mailto: aksharclinic@gmail.com` and `info@ aksharclinic.com` contain a
   literal space (invalid links), and several headings use per-letter
   `<span>`-style spacing for the letterpress animation effect.
4. Testimonial 2 reuses the name “dianne russell / co. founder” and the same
   author photo as testimonial 1; the FAQ “financing” answer talks about
   *dental insurance*; phone numbers differ per section
   (+91-93133 14270, +91 90235 39028, +91 97270 56309); opening hours say
   “Mon to Sat 10:00AM–8:00PM” in the CTA box but “Mon–Fri 8am–7pm, Sat
   9am–4pm, Sun closed” in the booking panel. All copied as-is.
5. `<html lang="zxx">` (the “not any language” code) comes from the template.
6. The booking form posts to `form-appointment.php` and the newsletter form to
   `form-process.php`; neither file exists, so submitting does nothing but show
   the inline validation messages. The live site is in the same state (both
   URLs return `403` there, `404` here, since Vercel is serving statics too).
   Wire them to a real endpoint (Formspree, Basin, a Vercel serverless
   function…) when you want the leads to actually arrive.

## Re-sync with the source

`../build.py` re-downloads the live page and re-applies the same localisation
rewrites, then reports any referenced asset that is missing:

```bash
python3 tools/build.py           # re-download index.html + assets, re-apply rewrites
python3 tools/build.py --offline # only re-check that every referenced file exists
```
