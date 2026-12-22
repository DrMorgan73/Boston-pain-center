// Logo & Pictures tests against local dev server. Run: node tests/pictures-test.mjs
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const PORT = 8798, BASE = 'http://localhost:' + PORT;
const stateFile = '/tmp/bpc-pictures-test-state.json';
try { fs.unlinkSync(stateFile); } catch {}
const env = { ...process.env, BPC_ADMIN_USER: 'owner1', BPC_ADMIN_PASS: 'owner-pass-123',
  BPC_ADMIN_SECRET: 'test-secret-pictures', BPC_CMS_STATE_FILE: stateFile };
delete env.BLOB_READ_WRITE_TOKEN; delete env.VERCEL;
const srv = spawn('node', ['tools/dev-server.mjs', String(PORT)], { cwd: ROOT, env, stdio: 'pipe' });
let fails = 0;
const ok = (name, cond, extra = '') => { console.log((cond ? 'PASS' : 'FAIL') + ' ' + name + (extra ? ' ' + extra : '')); if (!cond) fails++; };
const wait = ms => new Promise(r => setTimeout(r, ms));
async function req(p, opts = {}) {
  const r = await fetch(BASE + p, { redirect: 'manual', ...opts,
    headers: { 'content-type': 'application/json', ...(opts.cookie ? { cookie: opts.cookie } : {}) } });
  const text = await r.text(); let data = null; try { data = JSON.parse(text); } catch {}
  return { status: r.status, data, text, cookie: (r.headers.get('set-cookie') || '').split(';')[0] };
}
// 1x1 synthetic PNG
const PNG = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8Xw8AAwMCAO+ip1sAAAAASUVORK5CYII=';
try {
  await wait(700);
  let r = await req('/admin/pictures.html');
  ok('manager page 200', r.status === 200 && r.text.includes('Logo &amp; Pictures'));
  r = await req('/admin/login.html');
  ok('sign-in keeps password eye + forgot password',
    (r.text.includes('pwEye') || r.text.includes('pw-eye')) && r.text.includes('Forgot password?'));
  r = await req('/api/bpc-pictures');
  ok('unauthenticated list 401', r.status === 401);
  r = await req('/api/bpc-login', { method: 'POST', body: JSON.stringify({ username: 'owner1', password: 'owner-pass-123' }) });
  const owner = r.cookie; ok('owner login', r.status === 200);
  r = await req('/api/bpc-pictures', { cookie: owner });
  const ids = r.data.slots.map(s => s.id);
  ok('slots listed', ['logo', 'favicon', 'hero', 'roberto-photo', 'eddie-photo',
    'medcity-campus', 'medcity-skyline'].every(id => ids.includes(id)), ids.join(','));
  ok('local storage reported honestly', r.data.storage === 'local_dev');
  const logo = r.data.slots.find(s => s.id === 'logo');
  ok('logo starts at original', logo.isOriginal && logo.current.endsWith('boston-pain-center-logo-reversed.png'));
  // invalid uploads rejected
  r = await req('/api/bpc-pictures', { method: 'POST', cookie: owner, body: JSON.stringify(
    { action: 'upload', slot: 'logo', contentType: 'application/pdf', dataBase64: PNG }) });
  ok('wrong type 400', r.status === 400 && r.data.error === 'bad_type');
  r = await req('/api/bpc-pictures', { method: 'POST', cookie: owner, body: JSON.stringify(
    { action: 'upload', slot: 'logo', contentType: 'image/png', dataBase64: Buffer.from('not a png').toString('base64') }) });
  ok('fake png 400', r.status === 400 && r.data.error === 'bad_image');
  r = await req('/api/bpc-pictures', { method: 'POST', cookie: owner, body: JSON.stringify(
    { action: 'upload', slot: 'nope', contentType: 'image/png', dataBase64: PNG }) });
  ok('bad slot 400', r.status === 400);
  // upload synthetic logo + alt, publishes immediately
  r = await req('/api/bpc-pictures', { method: 'POST', cookie: owner, body: JSON.stringify(
    { action: 'upload', slot: 'logo', contentType: 'image/png', dataBase64: PNG,
      alt: { en: 'Test logo', es: 'Logotipo de prueba' } }) });
  ok('logo upload ok', r.status === 200 && !!r.data.url, r.data.url || '');
  const uploaded = r.data.url;
  r = await req('/api/bpc-content');
  ok('public content shows new logo + alt',
    r.data.content.media.logo === uploaded && r.data.content.media.logoAlt.es === 'Logotipo de prueba');
  r = await req('/' + uploaded);
  ok('uploaded file served', r.status === 200);
  // alt-only edit
  r = await req('/api/bpc-pictures', { method: 'POST', cookie: owner, body: JSON.stringify(
    { action: 'alt', slot: 'roberto-photo', alt: { en: 'Portrait test', es: 'Retrato de prueba' } }) });
  ok('alt edit ok', r.status === 200);
  r = await req('/api/bpc-content');
  ok('public alt updated', r.data.content.doctors[0].photoAlt.en === 'Portrait test');
  // viewer cannot change
  r = await req('/api/bpc-content', { method: 'POST', cookie: owner, body: JSON.stringify(
    { action: 'addUser', username: 'viewer1', password: 'viewer-pass-123', role: 'viewer' }) });
  r = await req('/api/bpc-login', { method: 'POST', body: JSON.stringify({ username: 'viewer1', password: 'viewer-pass-123' }) });
  const viewer = r.cookie;
  r = await req('/api/bpc-pictures', { cookie: viewer });
  ok('viewer can list', r.status === 200);
  r = await req('/api/bpc-pictures', { method: 'POST', cookie: viewer, body: JSON.stringify(
    { action: 'restore', slot: 'logo' }) });
  ok('viewer cannot restore 403', r.status === 403);
  // restore original
  r = await req('/api/bpc-pictures', { method: 'POST', cookie: owner, body: JSON.stringify(
    { action: 'restore', slot: 'logo' }) });
  ok('restore ok', r.status === 200 && r.data.slots.find(s => s.id === 'logo').isOriginal);
  r = await req('/api/bpc-content');
  ok('public logo restored', r.data.content.media.logo.endsWith('boston-pain-center-logo-reversed.png'));
  // medcity alt defaults present for editing
  r = await req('/api/bpc-pictures', { cookie: owner });
  const mc = r.data.slots.find(s => s.id === 'medcity-campus');
  ok('medcity alt default en/es', !!mc.alt && mc.alt.en.includes('Medical City') && mc.alt.es.includes('Medical City'));
  // script-bearing SVG rejected
  const badSvg = Buffer.from('<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>').toString('base64');
  r = await req('/api/bpc-pictures', { method: 'POST', cookie: owner, body: JSON.stringify(
    { action: 'upload', slot: 'logo', contentType: 'image/svg+xml', dataBase64: badSvg }) });
  ok('script svg rejected', r.status === 400 && r.data.error === 'bad_image');
  // unpublished draft edits survive a picture save
  r = await req('/api/bpc-content?admin=1', { cookie: owner });
  const draft2 = r.data.draft; draft2.identity.phone = '(617) 555-0111';
  await req('/api/bpc-content', { method: 'POST', cookie: owner, body: JSON.stringify({ action: 'save', content: draft2 }) });
  r = await req('/api/bpc-pictures', { method: 'POST', cookie: owner, body: JSON.stringify(
    { action: 'alt', slot: 'logo', alt: { en: 'Draft-safe logo', es: 'Logotipo' } }) });
  ok('alt save with pending draft', r.status === 200);
  r = await req('/api/bpc-content?admin=1', { cookie: owner });
  ok('draft phone preserved', r.data.draft.identity.phone === '(617) 555-0111');
  ok('published phone unchanged by draft', r.data.published.identity.phone === '(617) 361-2166');
  ok('published alt applied', r.data.published.media.logoAlt.en === 'Draft-safe logo');
  // history snapshot kept
  r = await req('/api/bpc-content?admin=1', { cookie: owner });
  ok('history snapshots recorded', r.data.history.some(h => /Logo & Pictures/.test(h.note)));
  // public wiring present
  r = await req('/assets/js/cms.js');
  ok('cms.js wires favicon + slots + phys photo',
    r.text.includes('media.favicon') && r.text.includes('SLOT_FILES') && r.text.includes('phys-photo'));
  r = await req('/index.html');
  ok('homepage loads cms.js', r.text.includes('cms.js'));
} finally { srv.kill(); }
console.log(fails === 0 ? 'ALL PICTURES TESTS PASS' : fails + ' FAILURES');
process.exit(fails ? 1 : 0);
