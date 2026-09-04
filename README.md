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
- 10 asset URLs referenced by the theme 404 on the live site too (stale
  template references); they 404 here identically.
- WordPress AJAX endpoints (admin-ajax.php, wpforms submit) are not
  replicated — form posts and calendar month-paging are visual only.
- Exception: the Age Gate plugin's birthdate check IS functional. Its
  client assets are vendored under `public/wp-content/plugins/age-gate/dist`
  and `api/age-gate-check.js` reimplements `/wp-json/age-gate/v3/check`
  (rewired in `vercel.json`), so the 21+ entry gate verifies for real.
