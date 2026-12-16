// BPC public media feed — Vercel Node Serverless Function.
// No authentication: returns only the public fields of uploaded media
// (title, description, URL, date, duration, category) for the public site's
// podcast / video-tips / resources pages. Never exposes record internals.
//
//   GET ?type=podcast|video|other -> { items: [...] } newest first
// Items match the shape the site's loadMedia() renderer expects:
//   { title:{en,es}, description:{en,es}, date, duration, categories:[],
//     audioUrl } for podcast, { ..., videoUrl } for video.

import { list } from '@vercel/blob';

const PREFIX = 'bpc-media/';
const TYPES = ['podcast', 'video', 'other'];

// Curated YouTube items (e.g. chosen by DrMorgan) merged after uploaded files.
// Shape matches what the site's loadMedia() renderer expects.
const YOUTUBE_FEATURES = {
  video: [
    {
      youtubeId: 'tAOv9hthD9U',
      title: { en: 'Why Coronavirus (COVID-19) Attacks the Body', es: 'Porque el Coronavirus (COVID-19) ataca el Cuerpo' },
      description: {
        en: 'Dr. Roberto Feliz explains how COVID-19 affects the body.',
        es: 'El Dr. Roberto Feliz explica cómo el COVID-19 afecta el cuerpo.',
      },
      date: '',
      duration: '',
      categories: [],
    },
  ],
  podcast: [],
  other: [],
};

const json = (res, obj, status = 200) => {
  res.status(status).setHeader('content-type', 'application/json');
  res.setHeader('cache-control', 'public, s-maxage=300, stale-while-revalidate=600');
  res.end(JSON.stringify(obj));
};

const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
function fmtDate(iso) {
  try {
    const d = new Date(iso + 'T12:00:00');
    return `${MONTHS[d.getMonth()]} ${d.getDate()}, ${d.getFullYear()}`;
  } catch { return iso || ''; }
}

export default async function handler(req, res) {
  // Private-Blob file proxy: ?file=bpc-media-files/<name> streams with token.
  const file = String(req.query.file || '');
  if (file) {
    if (!/^bpc-media-files\/[A-Za-z0-9._-]+$/.test(file) || !process.env.BLOB_READ_WRITE_TOKEN)
      return json(res, { ok: false, error: 'bad_file' }, 400);
    try {
      const { list } = await import('@vercel/blob');
      const { blobs } = await list({ prefix: file, limit: 5 });
      const hit = blobs.find(b => b.pathname === file);
      if (!hit) return json(res, { ok: false, error: 'not_found' }, 404);
      const r = await fetch(hit.url, { headers: { authorization: 'Bearer ' + process.env.BLOB_READ_WRITE_TOKEN } });
      if (!r.ok) return json(res, { ok: false, error: 'fetch_failed' }, 502);
      res.status(200);
      res.setHeader('content-type', r.headers.get('content-type') || 'application/octet-stream');
      res.setHeader('cache-control', 'public, s-maxage=3600');
      res.end(Buffer.from(await r.arrayBuffer()));
      return;
    } catch { return json(res, { ok: false, error: 'failed' }, 500); }
  }
  const type = String(req.query.type || '');
  if (!TYPES.includes(type)) return json(res, { ok: false, error: 'bad_type' }, 400);
  if (!process.env.BLOB_READ_WRITE_TOKEN) return json(res, { ok: true, items: [] });

  try {
    const { blobs } = await list({ prefix: PREFIX, limit: 500 });
    const records = [];
    for (const b of blobs) {
      if (!b.pathname.endsWith('.json')) continue;
      let r;
      try { r = await fetch(b.url, { headers: { authorization: 'Bearer ' + process.env.BLOB_READ_WRITE_TOKEN } }).then((x) => x.json()); } catch { continue; }
      if (!r || r.type !== type || !r.url) continue;
      records.push(r);
    }
    records.sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
    const items = records.map((r) => {
      const item = {
        title: r.title || { en: '', es: '' },
        description: r.description || { en: '', es: '' },
        date: fmtDate(r.date || (r.createdAt || '').slice(0, 10)),
        duration: r.duration || '',
        categories: r.category ? [r.category] : [],
      };
      const proxy = r.pathname ? '/api/bpc-media-public?file=' + encodeURIComponent(r.pathname) : r.url;
      if (type === 'podcast') item.audioUrl = proxy;
      else if (type === 'video') item.videoUrl = proxy;
      else item.fileUrl = proxy;
      return item;
    });
    for (const yt of YOUTUBE_FEATURES[type] || []) items.push(yt);
    return json(res, { ok: true, items });
  } catch {
    return json(res, { ok: true, items: [] });
  }
}
