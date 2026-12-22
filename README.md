# Boston Pain Center — Website

Commercial static website for Boston Pain Center (Boston, MA). Built with a Python
generator (`build.py`) that produces plain HTML/CSS/vanilla-JS — no build step needed
to edit output, but **edit `build.py` and re-run `python3 build.py`** rather than
hand-editing generated HTML, so header/footer/nav stay consistent.

## Structure

- `*.html` — 22 pages (generated; see `build.py` `main()`)
- `guides/` — 3 printable preparation guides (generated)
- `assets/css/style.css` — design system
- `assets/js/main.js` — nav, EN/ES toggle, accordions, filters, forms, booking flow
- `assets/js/payment-config.js` — **Stripe Payment Links go here** (empty until BPC provides them)
- `content/pricing.json` — service prices (empty = "price to be confirmed")
- `content/video-tips.json` — daily video tips (Dr. Roberto Feliz)
- `content/podcast.json` — weekly podcast episodes (Dr. Roberto Feliz)

## Owner to-dos before launch

1. **Prices** — fill `price` in `content/pricing.json` (leave `""` until confirmed).
2. **Stripe links** — paste BPC Stripe Payment Links into `assets/js/payment-config.js`.
   Empty links show "Online payment activating soon — call to book" (never a dead button).
3. **Contact details** — phone/address/hours are placeholders marked "to be verified".
4. **Physician bios & portraits** — both doctors show monogram placeholders; bios publish after verification.
5. **Pictures** — owner to supply; swap into page templates when ready.
6. **Content** — add daily tips to `content/video-tips.json`, weekly episodes to `content/podcast.json`
   (field format documented in each file's `_instructions`).
7. **HIPAA backend** — all forms are browser-side demos with reference numbers. Connect a
   HIPAA-compliant form/scheduling backend before collecting real patient information.

## Rebuild

```bash
python3 build.py
```

## Deploy

Any static host (Vercel, Netlify, GitHub Pages). `404.html` included.
## Back Office Theme Editor (CMS) — 100% site control

Staff sign in at `/admin/login.html` (password eye + forgot-password link to IEC),
then land in the **Theme Editor** (`/admin/cms.html`): left control panel, right
live preview of the public site (Desktop/Tablet/Phone toggle). Click any section
in the preview to jump to its controls. Changes preview instantly; nothing is
live until **Publish**.

- **Theme:** colors (primary/accent/background/text/header), fonts, logo, header
  style (dark/light), hero layout/image, button style, announcement bar,
  homepage section order (↑/↓) and show/hide.
- **Content:** identity (phone/address/hours/email), hero, services, conditions,
  doctors/team, nav, footer, booking settings, chat bot on/off + greeting,
  and every page's text EN/ES side by side + SEO title/description + page on/off.
- **Draft vs Publish:** Save draft (public unchanged) → Publish (live).
  Publish history with one-click rollback. Reset to default (owner) keeps history.
- **Users (owner only):** add/remove users, roles owner/editor/viewer.
  Viewer is read-only (cannot save/publish). Passwords scrypt-hashed.
  First owner is seeded from env `BPC_ADMIN_USER` / `BPC_ADMIN_PASS`;
  `BPC_ADMIN_SECRET` signs session cookies. Rotate the seed password after
  creating named users.
- **Media:** image upload in Theme panel uses existing Media storage
  (`/api/bpc-media`, Vercel Blob); manage files at `/admin/media.html`.
- **Seed content:** `data/content.json`, extracted from the current site by
  `node tools/extract-content.mjs` (no invented text). Public pages fetch
  `/api/bpc-content` and render over static HTML; if the API is down the static
  site (current content) stays up.
- **Forms stay demo-only** (labeled) until the HIPAA/BAA backend decision.
  Zero PHI in the CMS.
- **Local run:** `BPC_ADMIN_USER=owner BPC_ADMIN_PASS=<choose> BPC_ADMIN_SECRET=<random> node tools/dev-server.mjs`
  then http://localhost:8791/admin/login.html
- **Tests:** `node tests/cms-test.mjs` (pages, draft/publish/rollback, roles, hashing).

### Honest stubs / production notes
- State persistence: Vercel Blob (random-suffix JSON) when `BLOB_READ_WRITE_TOKEN`
  is set, else local `data/cms-state.json` (dev only). Blob state is last-write-wins:
  simultaneous editors can overwrite each other — move to a real DB (Postgres/Neon)
  before multi-editor production use. User password hashes live in that state file;
  a private DB is the right long-term home.
- Preview click-to-edit maps homepage sections + header/footer/banner; other pages
  open the Page text panel. Section order/hide applies to homepage.
- Chat bot FAQ answers (beyond greeting/title/on-off) still live in
  `assets/js/bpc-bot-data.js`. Podcast/video content still in `content/*.json`
  + Media.
- Passkey MFA not yet wired (password + eye + forgot link only).

## Back Office Logo & Pictures

`/admin/pictures.html` (linked in Back Office nav): upload/replace the site
logo, favicon, homepage hero background, Dr. Roberto Feliz photo, Dr. Eddie
Feliz photo, and the five Medical City pictures, with preview before save,
English/Spanish alt text, and Restore original. Saving publishes immediately
(previous version kept in CMS history). Files: PNG/JPG/WebP up to 3 MB; logo
also SVG; favicon PNG/SVG/WebP. Uploads go to Vercel Blob `bpc-pictures/`
when `BLOB_READ_WRITE_TOKEN` is set; on Vercel without it, upload returns an
honest storage error. Viewer role is read-only; editor/owner can change.
Tests: `node tests/pictures-test.mjs`.
