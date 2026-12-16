// Shared CMS store + auth for Boston Pain Center Back Office.
// State: { users:[{username,role,salt,hash,createdAt}], draft, published,
//          history:[{id,at,by,note,content}] }
// Persistence: Vercel Blob (random-suffix pathname, list-gated by token) when
// BLOB_READ_WRITE_TOKEN is set; otherwise local file data/cms-state.json
// (local dev only — Vercel filesystem is read-only). Seed content: data/content.json.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

export const ROLES = ['owner', 'editor', 'viewer'];
const LOCAL_FILE = process.env.BPC_CMS_STATE_FILE ||
  path.join(process.cwd(), 'data', 'cms-state.json');
const SEED_FILE = path.join(process.cwd(), 'data', 'content.json');

export const json = (res, obj, status = 200) => {
  res.status(status).setHeader('content-type', 'application/json');
  res.end(JSON.stringify(obj));
};
export function getCookie(header, name) {
  if (!header) return null;
  for (const part of header.split(';')) {
    const i = part.indexOf('=');
    if (i < 0) continue;
    if (part.slice(0, i).trim() === name) return part.slice(i + 1).trim();
  }
  return null;
}
// Session cookie: user.role.exp.sig  (legacy user.exp.sig = owner)
export function sessionFrom(req) {
  const secret = process.env.BPC_ADMIN_SECRET;
  const value = getCookie(req.headers.cookie, 'bpc_session');
  if (!secret || !value) return null;
  const parts = value.split('.');
  let user, role, exp, sig;
  if (parts.length === 4) [user, role, exp, sig] = parts;
  else if (parts.length === 3) { [user, exp, sig] = parts; role = 'owner'; }
  else return null;
  if (!/^[A-Za-z0-9_-]{1,64}$/.test(user) || !ROLES.includes(role) || !/^\d+$/.test(exp)) return null;
  if (Number(exp) * 1000 < Date.now()) return null;
  const payload = parts.length === 4 ? `${user}.${role}.${exp}` : `${user}.${exp}`;
  const expected = crypto.createHmac('sha256', secret).update(payload).digest('hex');
  if (sig.length !== expected.length) return null;
  if (!crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) return null;
  return { user, role };
}
export function makeSessionCookie(user, role) {
  const secret = process.env.BPC_ADMIN_SECRET;
  const exp = Math.floor(Date.now() / 1000) + 7 * 24 * 3600;
  const sig = crypto.createHmac('sha256', secret).update(`${user}.${role}.${exp}`).digest('hex');
  return `bpc_session=${user}.${role}.${exp}.${sig}; Path=/; Max-Age=604800; HttpOnly; SameSite=Lax; Secure`;
}
export function hashPassword(password, salt = crypto.randomBytes(16).toString('hex')) {
  const hash = crypto.scryptSync(String(password), salt, 64).toString('hex');
  return { salt, hash };
}
export function verifyPassword(password, salt, hash) {
  const got = crypto.scryptSync(String(password), salt, 64);
  const exp = Buffer.from(hash, 'hex');
  return got.length === exp.length && crypto.timingSafeEqual(got, exp);
}
export function seedContent() {
  return JSON.parse(fs.readFileSync(SEED_FILE, 'utf8'));
}
function emptyState() {
  const seed = seedContent();
  return { users: [], draft: seed, published: seed, history: [] };
}
async function blobStore() {
  const { list, put } = await import('@vercel/blob');
  return { list, put };
}
export async function loadState() {
  if (process.env.BLOB_READ_WRITE_TOKEN) {
    try {
      const { list } = await blobStore();
      const { blobs } = await list({ prefix: 'bpc-cms/state-', limit: 50 });
      const jsonBlobs = blobs.filter(b => b.pathname.endsWith('.json'))
        .sort((a, b) => new Date(b.uploadedAt) - new Date(a.uploadedAt));
      if (jsonBlobs.length) {
        const r = await fetch(jsonBlobs[0].url, { headers: { authorization: 'Bearer ' + process.env.BLOB_READ_WRITE_TOKEN } });
        if (r.ok) return await r.json();
      }
    } catch { /* fall through to seed */ }
    return emptyState();
  }
  try { return JSON.parse(fs.readFileSync(LOCAL_FILE, 'utf8')); }
  catch { return emptyState(); }
}
export async function saveState(state) {
  if (process.env.BLOB_READ_WRITE_TOKEN) {
    const { put } = await blobStore();
    await put(`bpc-cms/state-${Date.now()}.json`, JSON.stringify(state), {
      access: 'private', addRandomSuffix: true, contentType: 'application/json',
    });
    return;
  }
  fs.mkdirSync(path.dirname(LOCAL_FILE), { recursive: true });
  const tmp = LOCAL_FILE + '.tmp';
  fs.writeFileSync(tmp, JSON.stringify(state));
  fs.renameSync(tmp, LOCAL_FILE);
}
// Ensure the env-configured owner exists (first run / recovery path).
export async function ensureOwner(state) {
  const u = (process.env.BPC_ADMIN_USER || '').trim();
  const p = process.env.BPC_ADMIN_PASS || '';
  if (u && p && !state.users.some(x => x.username === u)) {
    state.users.push({ username: u, role: 'owner', ...hashPassword(p), createdAt: new Date().toISOString(), seed: true });
    await saveState(state);
  }
  return state;
}
export const publicUser = u => ({ username: u.username, role: u.role, createdAt: u.createdAt });
