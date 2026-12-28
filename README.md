# Altísima Winery — site replica

Exact replica of https://altisimawinery.com/ (Astra + Elementor + Slider
Revolution WordPress build), captured 2026-09-04, served as a static Vite
site for the EleVint Shelby website editor.

## Structure

- `index.html` — homepage (Vite build entry)
- `public/<slug>/index.html` — every other page (46 pages total, including
  event pages, blog posts and policy pages)
- `public/wp-content`, `public/wp-includes` — the site's own CSS/JS/images/
  fonts, localized so no request hits the live WordPress origin
- `src/main.tsx` — stub; there is no client-side app shell

All first-party URLs were rewritten root-relative. Third-party embeds
(Google Fonts, Mailchimp, Instagram CDN) stay remote, as on the live site.

Known parity notes:
- Elementor webpack handler chunks (and lightbox dialog/share-link libs) are
  vendored under `public/wp-content/plugins/elementor/assets/` so the static
  mirror no longer throws `Loading chunk N failed`.
- Missing capture images (horizontal logo, gallery thumbs, testimonial
  avatars, etc.) are remapped to existing Altísima assets already in the tree.
- The hanging OpenTable reservation widget loader is replaced with a fast
  CTA button to OpenTable (`rid=1238563`) on `/reservations/`, `/faq/`, and
  `/gaspars-restaurant/`.
- `public/js/altisima-static.js` provides lightweight menu/toggle/carousel
  fallbacks if a third-party handler is absent.
- WordPress AJAX endpoints (wpforms submit, calendar month-paging) remain
  visual-only. Residual `/wp-json/*` and `/xmlrpc.php` probes rewrite to
  `api/static-empty.js` (Age Gate keeps `api/age-gate-check.js`).
- Exception: the Age Gate plugin's birthdate check IS functional. Its
  client assets are vendored under `public/wp-content/plugins/age-gate/dist`
  and `api/age-gate-check.js` reimplements `/wp-json/age-gate/v3/check`
  (rewired in `vercel.json`), so the 21+ entry gate verifies for real.
- Third-party Instagram CDN embeds can still 403 independently of this
  mirror; they are remote, not local `/wp-content` assets.
