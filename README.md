# Justify Local redesign (local preview build)

A static, multi-page redesign of justifylocal.com. Built locally only: nothing has been deployed, published, or pushed.

## Run it

Needs Node.js 18 or newer.

```bash
npx serve site -l 5180
# then open http://localhost:5180
```

Windows PowerShell, one line, from the folder that holds `jl-redesign.zip` (refresh the browser tab once if it opens before the server is ready):

```powershell
Expand-Archive -Force .\jl-redesign.zip .\jl-redesign; Start-Process http://localhost:5180; npx -y serve .\jl-redesign\site -l 5180
```

No Node? `python -m http.server 5180 -d site` works too.

## What is inside

- `site/`: the finished static site (18 HTML files, one CSS file, one small JS file, self-hosted fonts, images, `sitemap.xml`, `robots.txt`)
- `src/`: the generator. `content.py` holds every fact with its source page; `build.py` writes the pages. Edit, then run `python3 src/build.py` (paths in the script point at `/workspace/jl-redesign`; change `ROOT` and `A` if you move it)
- `audit.md`: the audit of the live site

## Pages
`/`, `/services/`, five service pages (same URLs as the live site), `/about/`, `/our-results/`, `/faqs/`, `/blogs/` (links to the live posts), `/contact/`, `/request-your-free-gbp-audit/`, `/privacy-policy/`, `/terms-and-conditions/`, `/ada-compliance/`, `/thank-you/`, `/404.html`

## Before launch
- Forms are not connected. They show a "preview build" notice on submit. Wire them to the CRM or form handler (`[FORM ENDPOINT: connect]`)
- Search the HTML for `class="ph"`: every amber dashed tag is a placeholder that must be filled or removed
- Legal pages are copied word for word from the live site and need legal review (the terms say "Country refers to: American Samoa")
- Canonical URLs already point at https://justifylocal.com with the live slugs, so the URL structure carries over

## Credits
- Logo: Justify Local's own `JL-updated-Color-Logo.png`, byte-identical to the live file (sha256 262259f2...65909)
- Photo: `jl-seo.jpg` from justifylocal.com
- US coverage map: the 313-city SVG from the live home page, recolored
- Fonts: Figtree and JetBrains Mono (SIL Open Font License), self-hosted
- Icons: Lucide (ISC license) paths, inline
- Quality pass followed the unslop method by Damir Sokolovsky (@heydamir), CC BY 4.0, https://github.com/heydamir/unslop
