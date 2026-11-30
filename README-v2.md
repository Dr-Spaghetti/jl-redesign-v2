# Justify Local redesign, v2 (local preview build)

v2 replaces the v1 build that Nick rejected. Nothing has been deployed, published, pushed, or paid for. Every tool used is $0: GSAP 3.15 (free, including ScrollTrigger and SplitText), Lenis (MIT), three.js (MIT), esbuild.

## Run it
```bash
npx serve site-v2 -l 5181      # open http://localhost:5181
```
No Node? Run `python -m http.server 5181 -d site-v2`.

## Layout
- `site-v2/`: the static site: 18 HTML pages, `assets/css/site.css`, `assets/js/main.js` (GSAP + ScrollTrigger + SplitText + Lenis + features, 59 KB gzip), `assets/js/hero.js` (three.js WebGL hero, lazy-loaded, 137 KB gzip), `assets/data/us.json` (the 313-city map), images taken from the live site, and self-hosted fonts.
- `src/build_v2.py` (+ `build_v2_head.py`, `content.py`): the page generator. Run `python3 src/build_v2.py`.
- `v2build/src/{main,hero}.js`: JS sources. To rebuild: `cd v2build && npm i && npx esbuild src/main.js --bundle --minify --format=iife --target=es2019 --outfile=../site-v2/assets/js/main.js` (do the same for hero.js).
- `qa/`: screenshots (`after-v2/`), videos, Lighthouse (`lighthouse-v2/`), logo gate (`logo-v2/`), contrast, interaction, and link reports, plus the scripts that produced them.

## Before launch
- Remove `<meta name="robots" content="noindex, nofollow">` from every page and replace the `Disallow: /` in `robots.txt`. Both are there on purpose for the preview.
- Connect the forms. Right now they show a preview notice and send nothing.
- Fill every `[PLACEHOLDER: ...]` with confirmed facts, or remove it.
