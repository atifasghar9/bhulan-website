# Bhulan ERP website (bhulanerp.com)

Static marketing site. No build step.

- `public/` holds the site: `index.html` (logos are embedded inside it), images, `robots.txt`.
- `wrangler.jsonc` tells Cloudflare to serve `public/` from the Worker named `bhulanerp`.

## How updates go live
Cloudflare Workers Builds watches the `main` branch. Every change merged into `main`
deploys to bhulanerp.com automatically within a minute or two. No zip uploads.

## Hidden from Google for now
- `public/index.html`: `<meta name="robots" content="noindex, nofollow">`
- `public/robots.txt`: `Disallow: /`

To let Google list the site: delete that meta line and change robots.txt to `Allow: /`.

Contact email on the site: hello@bhulanerp.com (Cloudflare Email Routing).
