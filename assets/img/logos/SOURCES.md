# Client logo sources (v2.1 retip)

Official original files, copied byte-for-byte. No recolor, crop, mask, ring, plate, disc, or trace.

## Official uncut files used in this build

| File | Firm | Source | Notes |
|---|---|---|---|
| omega-law-group.svg | Omega Law Group | https://www.omegalaw.com/wp-content/themes/omega-rebuild/assets/app/svg/weblogo.svg | True vector (viewBox 1877.33×269.62), collected 2026-10-09 for the calculators logo library. Dark/gold lockup for light backgrounds. sha256 0fdef5f22a3ee12099c6e361e6690eb9c580c12f2d9d3b6b02e073439f8111a1 |
| hennessey-digital-mark.svg | Hennessey Digital | Inline header SVG from https://hennessey.com/ (viewBox 249.31×249.3). The black square and cyan rule are part of the official mark. | Used on light Our Results case cards. sha256 13fcfbbac87c25048572ec502975506e26f4094fdac2db7abf8ad2edba296481 |
| hennessey-digital.svg | Hennessey Digital | Footer wordmark from https://hennessey.com/, official client pack 2026-10-18. White variant for dark backgrounds. sha256 c8f3b12b1246a1b2a03c9ce0e4550072db3636261ca789a0935bf682c28be0f2 |
| bader-law.svg | Bader Law | Footer of https://baderlaw.com/, official client pack 2026-10-18. White variant. Only change from capture: viewBox="0 0 267 46" added so `<img>` can scale; no path/fill/geometry change. sha256 c31394c40070b86135979a6533bc0caf6dc06a58686f651b27d67a979097d574 |
| cck.svg | Chisholm Chisholm & Kilpatrick | https://cck-law.com/wp-content/uploads/2019/10/CCK-logo-white-capitalized.svg byte-for-byte. sha256 6ae017e00e46921933580bb9bffb5c72826b14a3c8f780d3571c54141c342d9c |
| crisp.svg | Crisp | https://crisp.co/wp-content/uploads/2024/02/crisp-logowhite.svg byte-for-byte. sha256 de6022ce4c2c11e66f296550efb5425009ca632d5e327757f74cea34c7906d61 |
| jacoby-meyers.svg | Jacoby & Meyers | https://www.jacobyandmeyers.com/wp-content/uploads/2025/03/logo_white.svg byte-for-byte. sha256 4e4d76e089cfeb02b743cf4dab2a38b69612f705696379b995aff7bca21d47e9 |
| john-foy.svg | John Foy & Associates | https://www.johnfoy.com/wp-content/themes/john-foy-rebuild/assets/app/img/john-foy-and-associates-logo-white.svg byte-for-byte (377,078 bytes). sha256 e0a426f3dc35dcfb7984f35db7a8e14e9033f1a2843f0da3b10a7874d559dccf |

The six white wordmarks above match the official client pack documented in jl-hf-v2 `assets/clients/SOURCE.txt` (collected 2026-10-18).

## No official uncut source found in this repo or the existing official pack

These firms still use the justifylocal.com WP uploads (`*.webp` in this folder, matching `audit/assets2/logos/*.png` at 372×372). Those files are circular-plate derivatives (logo composited onto a disc with a ring), not official original artwork. They are no longer given a CSS circular mask, but the plate is baked into the file. Official uncut originals were not found on disk for:

- Superior Carpet Cleaning & Air Ducts (sup.webp)
- Morris Bart (mb.webp)
- New Frontier Immigration Law (nf.webp)
- NextLaw - Seattle (nelaw.webp)
- Schiller & Hamilton (sc.webp)
- Siegfried & Jensen (sj.webp)
- New York Life (newlife.webp)
- Sweet James Accident Attorneys (SWlogo2.webp)
- TrimBody M.D. (tmd.webp)
- East Cherokee Veterinary Clinic (Untitled-3.webp)
- Laborde Earles Injury Lawyers (lel.webp)

Interbeing Health Beverly Hills is intentionally shown without a logo (live image is a different brand).

The 160×160 `.webp` files are downscaled from the 372×372 plated PNGs. They were not upscaled. The 372 PNGs live in `/workspace/jl-redesign/audit/assets2/logos/` (not previously in the git repo) and are the same plated art.
