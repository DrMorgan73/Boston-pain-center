// BPC Back Office — Logo & Pictures manager API.
// Slots are the real logo/pictures used on public pages. Values live in the
// CMS content (same store as /api/bpc-content: Vercel Blob state when
// BLOB_READ_WRITE_TOKEN is set, local data/cms-state.json in dev).
// Uploaded files go to Vercel Blob (bpc-pictures/) when the token is set;
// in local dev only (no VERCEL env) they are written to data/uploads/ so the
// flow can be verified end to end. On Vercel without the token, upload fails
// honestly with storage_not_configured — never a fake success.
// Every change publishes immediately (draft + published) and snapshots the
// previous published content into CMS history, same as Publish.
// Roles: viewer reads; editor/owner changes (same gate as content editing).
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { json, sessionFrom, loadState, saveState, ensureOwner } from './_cms.js';

const MAX_BYTES = 3 * 1024 * 1024;
const MIME_EXT = { 'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp', 'image/svg+xml': 'svg' };
const RASTER = ['image/png', 'image/jpeg', 'image/webp'];

// get/set operate on a content object. original = restore target ('' = none).
export const SLOTS = [
  { id: 'logo', label: 'Site logo (header + footer, every page)', kinds: [...RASTER, 'image/svg+xml'],
    original: 'assets/images/boston-pain-center-logo-reversed.png',
    get: c => c.media?.logo || '', set: (c, v) => { c.media = c.media || {}; c.media.logo = v; },
    getAlt: c => c.media?.logoAlt || { en: 'Boston Pain Center Inc.', es: 'Boston Pain Center Inc.' },
    setAlt: (c, a) => { c.media = c.media || {}; c.media.logoAlt = a; } },
  { id: 'favicon', label: 'Favicon (browser tab icon, every page)', kinds: ['image/png', 'image/svg+xml', 'image/webp'],
    original: 'assets/favicon.svg',
    get: c => c.media?.favicon || '', set: (c, v) => { c.media = c.media || {}; c.media.favicon = v; },
    getAlt: () => null, setAlt: () => {} },
  { id: 'hero', label: 'Homepage hero background picture', kinds: RASTER,
    original: '',
    get: c => c.theme?.heroImage || '', set: (c, v) => { c.theme = c.theme || {}; c.theme.heroImage = v; c.media = c.media || {}; c.media.heroImage = v; },
    getAlt: () => null, setAlt: () => {} },
  { id: 'roberto-photo', label: 'Dr. Roberto Feliz photo (homepage + profile page)', kinds: RASTER,
    original: 'assets/images/roberto-feliz-portrait.jpg',
    get: c => c.doctors?.[0]?.photo || '', set: (c, v) => { if (c.doctors?.[0]) c.doctors[0].photo = v; },
    getAlt: c => c.doctors?.[0]?.photoAlt || { en: 'Dr. Roberto Feliz — Boston Pain Center', es: 'Dr. Roberto Feliz — Boston Pain Center' },
    setAlt: (c, a) => { if (c.doctors?.[0]) c.doctors[0].photoAlt = a; } },
  { id: 'eddie-photo', label: 'Dr. Eddie Feliz photo (homepage team card)', kinds: RASTER,
    original: '',
    get: c => c.doctors?.[1]?.photo || '', set: (c, v) => { if (c.doctors?.[1]) c.doctors[1].photo = v; },
    getAlt: c => c.doctors?.[1]?.photoAlt || { en: 'Dr. Eddie Feliz — Boston Pain Center', es: 'Dr. Eddie Feliz — Boston Pain Center' },
    setAlt: (c, a) => { if (c.doctors?.[1]) c.doctors[1].photoAlt = a; } },
  ...[
    ['medcity-campus', 'Medical City — campus picture', 'assets/images/medcity/campus-dawn.jpg', {'en': 'Concept rendering of the future Medical City of Boston campus at dawn — pavilions and terraced gardens above the river, with the Boston skyline behind', 'es': 'Representación conceptual del futuro campus de Medical City of Boston al amanecer — pabellones y jardines en terrazas sobre el río, con el horizonte de Boston detrás'}],
    ['medcity-atrium', 'Medical City — atrium picture', 'assets/images/medcity/atrium.jpg', {'en': 'Concept rendering of the central healing hall — a light-filled atrium with trees, gardens, and a reflecting pool', 'es': 'Representación conceptual del salón central de sanación — un atrio lleno de luz con árboles, jardines y un estanque de reflejo'}],
    ['medcity-garden', 'Medical City — garden picture', 'assets/images/medcity/garden.jpg', {'en': 'Concept rendering of a healing garden courtyard with a reflecting pool, between brick-and-glass pavilions', 'es': 'Representación conceptual de un jardín curativo con un estanque de reflejo, entre pabellones de ladrillo y cristal'}],
    ['medcity-infirmary', 'Medical City — infirmary picture', 'assets/images/medcity/infirmary.jpg', {'en': 'Concept rendering of a Right to Try Infirmary suite — calm advanced care with warm wood, family seating, and a garden view', 'es': 'Representación conceptual de una suite del Right to Try Infirmary — cuidado avanzado y sereno, con madera cálida, espacio para la familia y vista al jardín'}],
    ['medcity-skyline', 'Medical City — Boston skyline picture', 'assets/images/medcity/boston-skyline.jpg', {'en': 'Photograph of Boston at dusk — the John Hancock Tower and Back Bay above the Charles River', 'es': 'Fotografía de Boston al atardecer — la torre John Hancock y Back Bay sobre el río Charles'}],
  ].map(([id, label, original, defaultAlt]) => ({
    id, label, kinds: RASTER, original,
    get: c => c.media?.slots?.[id]?.url || '',
    set: (c, v) => { c.media = c.media || {}; c.media.slots = c.media.slots || {};
      c.media.slots[id] = { ...(c.media.slots[id] || {}), url: v }; },
    getAlt: c => c.media?.slots?.[id]?.alt || defaultAlt,
    setAlt: (c, a) => { c.media = c.media || {}; c.media.slots = c.media.slots || {};
      c.media.slots[id] = { ...(c.media.slots[id] || {}), alt: a }; },
  })),
];
const slotById = id => SLOTS.find(s => s.id === id);
const clean = (v, max) => String(v == null ? '' : v).replace(/[\x00-\x1f]/g, '').trim().slice(0, max);

function sniff(buf, mime) {
  if (mime === 'image/png') return buf.length > 8 && buf.subarray(0, 8).equals(Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]));
  if (mime === 'image/jpeg') return buf.length > 3 && buf[0] === 0xff && buf[1] === 0xd8 && buf[2] === 0xff;
  if (mime === 'image/webp') return buf.length > 12 && buf.toString('ascii', 0, 4) === 'RIFF' && buf.toString('ascii', 8, 12) === 'WEBP';
  if (mime === 'image/svg+xml') {
    const t = buf.toString('utf8');
    return /<svg[\s>]/i.test(t) && !/<script|<foreignObject|<iframe|javascript:|data:text\/html|\son\w+\s*=/i.test(t);
  }
  return false;
}

async function storeFile(slot, buf, mime) {
  const name = `${slot.id}-${Date.now()}-${crypto.randomBytes(4).toString('hex')}.${MIME_EXT[mime]}`;
  if (process.env.BLOB_READ_WRITE_TOKEN) {
    const { put } = await import('@vercel/blob');
    const blob = await put(`bpc-pictures/${name}`, buf, { access: 'public', contentType: mime });
    return blob.url;
  }
  if (process.env.VERCEL) {
    const e = new Error('storage_not_configured'); e.code = 'storage_not_configured'; throw e;
  }
  const dir = path.join(process.cwd(), 'data', 'uploads');
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, name), buf);
  return `data/uploads/${name}`;
}

// Apply a picture change to published AND draft (unpublished Theme Editor
// draft edits are preserved), snapshotting the previous published content.
function publish(state, session, note, apply) {
  state.history.unshift({ id: crypto.randomUUID(), at: new Date().toISOString(),
    by: session.user, note, content: JSON.parse(JSON.stringify(state.published)) });
  state.history = state.history.slice(0, 30);
  apply(state.published);
  apply(state.draft);
}

const view = (state) => SLOTS.map(s => ({
  id: s.id, label: s.label, kinds: s.kinds, original: s.original,
  current: s.get(state.published) || s.original,
  isOriginal: !s.get(state.published) || s.get(state.published) === s.original,
  alt: s.getAlt(state.published),
}));

export default async function handler(req, res) {
  try {
    const session = sessionFrom(req);
    if (!session) return json(res, { ok: false, error: 'auth' }, 401);
    let state = await ensureOwner(await loadState());
    const storage = process.env.BLOB_READ_WRITE_TOKEN ? 'blob'
      : process.env.VERCEL ? 'not_configured' : 'local_dev';

    if (req.method === 'GET')
      return json(res, { ok: true, me: session, storage, maxBytes: MAX_BYTES, slots: view(state) });
    if (req.method !== 'POST') return json(res, { ok: false, error: 'method' }, 405);
    if (!(session.role === 'owner' || session.role === 'editor'))
      return json(res, { ok: false, error: 'forbidden_viewer' }, 403);

    const b = req.body || {};
    const slot = slotById(String(b.slot || ''));
    if (!slot) return json(res, { ok: false, error: 'bad_slot' }, 400);

    if (b.action === 'upload') {
      const mime = String(b.contentType || '');
      if (!slot.kinds.includes(mime)) return json(res, { ok: false, error: 'bad_type' }, 400);
      const b64 = String(b.dataBase64 || '');
      if (b64.length > Math.ceil(MAX_BYTES / 3) * 4 + 4)
        return json(res, { ok: false, error: 'too_large' }, 413);
      const buf = Buffer.from(b64, 'base64');
      if (!buf.length) return json(res, { ok: false, error: 'empty_file' }, 400);
      if (buf.length > MAX_BYTES) return json(res, { ok: false, error: 'too_large' }, 413);
      if (!sniff(buf, mime)) return json(res, { ok: false, error: 'bad_image' }, 400);
      let url;
      try { url = await storeFile(slot, buf, mime); }
      catch (e) {
        if (e.code === 'storage_not_configured')
          return json(res, { ok: false, error: 'storage_not_configured' }, 503);
        throw e;
      }
      publish(state, session, `Logo & Pictures: ${slot.label}`, c => {
        slot.set(c, url);
        if (b.alt && slot.getAlt(c) !== null)
          slot.setAlt(c, { en: clean(b.alt.en, 200), es: clean(b.alt.es, 200) });
      });
      await saveState(state);
      return json(res, { ok: true, url, slots: view(state) });
    }
    if (b.action === 'alt') {
      if (slot.getAlt(state.published) === null) return json(res, { ok: false, error: 'no_alt' }, 400);
      publish(state, session, `Logo & Pictures alt text: ${slot.label}`, c =>
        slot.setAlt(c, { en: clean(b.alt?.en, 200), es: clean(b.alt?.es, 200) }));
      await saveState(state);
      return json(res, { ok: true, slots: view(state) });
    }
    if (b.action === 'restore') {
      publish(state, session, `Logo & Pictures restore: ${slot.label}`, c => slot.set(c, slot.original));
      await saveState(state);
      return json(res, { ok: true, slots: view(state) });
    }
    return json(res, { ok: false, error: 'bad_action' }, 400);
  } catch (e) {
    return json(res, { ok: false, error: 'failed', detail: String(e && e.message || e).slice(0, 200) }, 500);
  }
}
