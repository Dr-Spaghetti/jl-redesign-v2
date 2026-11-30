# Justify Local redesign v2.1

Preview-only static build. Branch `v2.1` — do not merge to `main` without Nick's approval.

This tree is the compiled site plus the generator (`src/build_v2.py`, `src/build_v2_head.py`, `src/content.py`, `src/data/us.json`, `v2build/src/{main,hero}.js`) so later rebuilds keep the v2.1 fixes.

Coverage map: 304 sourced cities (U.S. Census Bureau 2024 National Places Gazetteer + kelvins/US-Cities-Database). Fake/wrong points removed. See `src/data/us-json-rebuild-log.json`.

Rebuild HTML: `python3 src/build_v2.py` (the generator's ROOT currently writes `/workspace/jl-redesign/site-v2`).
Rebuild JS: `cd v2build && npm i && npx esbuild src/main.js --bundle --minify --format=iife --target=es2019 --outfile=../assets/js/main.js` (same for hero.js).

Logos are untouched. Preview is noindex. Do not create a new Vercel share link (Hobby allows one; it would revoke the link already sent).
