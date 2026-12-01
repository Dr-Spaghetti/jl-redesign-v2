# Justify Local redesign v2.1

Preview-only static build. Branch `v2.1` — do not merge to `main` without Nick's approval.

This tree is the compiled site plus the generator (`src/build_v2.py`, `src/build_v2_head.py`, `src/content.py`, `src/data/us.json`, `v2build/src/{main,hero}.js`) so later rebuilds keep the v2.1 fixes.

Coverage map: 303 sourced cities (v2.1d dropped "Manhattan, NY", a duplicate of New York, NY) (U.S. Census Bureau 2024 National Places Gazetteer + kelvins/US-Cities-Database). Fake/wrong points removed. See `src/data/us-json-rebuild-log.json`.

Rebuild HTML: `V2_ROOT=$PWD python3 src/build_v2.py` (without `V2_ROOT` the generator writes `/workspace/jl-redesign/site-v2`).
OG card: `python3 src/og/render_og.py` renders `src/og/og-card.html` (Figtree) to `src/data/og-card.jpg`; the build copies it to `assets/img/`.
Rebuild JS: `cd v2build && npm i && npx esbuild src/main.js --bundle --minify --format=iife --target=es2019 --outfile=../assets/js/main.js` (same for hero.js).

Logos are untouched. Preview is noindex. Do not create a new Vercel share link (Hobby allows one; it would revoke the link already sent).

## Open items carried off the page (v2.1d)

- **Legal pages need a legal pass before launch.** Privacy, Terms, and Accessibility were ported from the live site. Generator leftovers (placeholder country lines) were replaced with neutral wording because no primary formation-state record was verified. Accessibility has no conformance target (for example WCAG 2.2 AA), no phone/email route, and no response time. These notes used to show on the page; they now live here.
- **TermsFeed credit kept (free-plan requirement), moved to the foot.** The two mid-paragraph "created with the help of…" sentences were removed. Privacy and Terms each end with one muted 13px line linking the generator on termsfeed.com (`rel=noopener`). See termsfeed.com/help/agreement-credits-link. Removing it entirely needs a paid TermsFeed plan or a lawyer rewrite.
- **Video endorsements section is hidden** (`hidden` on the section) until publishable embeds exist.
- **Omega's truncated quote is not shown.** The live site cuts it mid-word and no full text is on file. Sisu and NextLaw show their first complete sentence, verbatim.
- **AI search checkbox on the audit form is hidden and disabled** until Nick or Vinny confirm the offer.

## v2.1e notes
- `studio-360.*` (carried a "Meta AI" watermark) is deleted. Every placement and the OG card now use `vinny-360-camera` (the real JL photo already in the repo). The listing illustration's second thumbnail became an "Office photos" text tile so the same photo isn't shown twice.
- Hennessey Digital tour tile now opens the "Hennessey Digital" Google Maps listing (cid 10888819167099891350, internet marketing service, hennessey.com). The old marquee cid opened "Hennessey Studios" at the same address. Vinny should confirm which listing carries the 360° tour.
- NextLaw tile is labelled Olympia (its listing is NextLaw PLLC, 115 State Ave NE, Olympia WA).
- Tour logos: wordmarks with aspect ≥5:1 span 2 columns below 600px (≥4:1 below 360px); heights floor at 29px in the area formula. No logo renders under 28px at 320/390/768/1024/1440.
