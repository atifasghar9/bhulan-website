# Bhulan ERP website (bhulanerp.com)

Static marketing site. No build step.

- `public/` holds the site: `index.html` (logos are embedded inside it), images, `robots.txt`.
- `wrangler.jsonc` tells Cloudflare to serve `public/` from the Worker named `bhulanerp`.

## How updates go live
Cloudflare Workers Builds watches the `main` branch. Every change merged into `main`
deploys to bhulanerp.com automatically within a minute or two. No zip uploads.

## Public and indexed (since 7 Dec 2026)
- `robots.txt` allows all and points to `sitemap.xml`.
- Urdu site at `/ur/` (right-to-left, Noto Nastaliq Urdu). Urdu text is in `tools/ur_text.py`;
  when you add or change English text, add its Urdu line there, then rebuild. Mock-up screens stay English.
- Industry landing pages (e.g. `/poultry-farm-software/`) are copies of `index.html` with their own
  title, description and canonical URL. After editing `public/index.html`, run
  `python3 tools/build_pages.py` to rebuild them and `sitemap.xml`, then commit everything.
- Preview image for WhatsApp/Facebook/LinkedIn: `public/og-image.jpg` (1200x630).
- Bump `<meta name="site-version">` in index.html on each change to confirm a deploy.

Contact email on the site: hello@bhulanerp.com (Cloudflare Email Routing).
