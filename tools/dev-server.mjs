// Local dev server: static files + /api/* handlers (Vercel-style req/res shim).
// Usage: BPC_ADMIN_USER=owner BPC_ADMIN_PASS=... BPC_ADMIN_SECRET=... node tools/dev-server.mjs [port]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const PORT = Number(process.argv[2] || 8791);
const MIME = { '.html':'text/html', '.css':'text/css', '.js':'text/javascript', '.json':'application/json',
  '.png':'image/png', '.jpg':'image/jpeg', '.svg':'image/svg+xml', '.ico':'image/x-icon' };
const apiCache = {};
async function apiHandler(name) {
  if (!apiCache[name]) apiCache[name] = (await import(path.join(ROOT, 'api', name + '.js'))).default;
  return apiCache[name];
}
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  // Vercel-style res shim
  res.status = c => { res.statusCode = c; return res; };
  const origSet = res.setHeader.bind(res);
  res.setHeader = (k, v) => { origSet(k, v); return res; };
  try {
    if (url.pathname.startsWith('/api/')) {
      const name = url.pathname.slice(5);
      if (!/^[a-z0-9-]+$/.test(name)) { res.statusCode = 404; return res.end('{}'); }
      req.query = Object.fromEntries(url.searchParams);
      const chunks = []; for await (const c of req) chunks.push(c);
      const raw = Buffer.concat(chunks).toString();
      req.body = raw ? JSON.parse(raw) : {};
      const handler = await apiHandler(name);
      return await handler(req, res);
    }
    let file = decodeURIComponent(url.pathname);
    if (file.endsWith('/')) file += 'index.html';
    const full = path.join(ROOT, file);
    if (!full.startsWith(ROOT) || !fs.existsSync(full) || fs.statSync(full).isDirectory()) {
      res.statusCode = 404; res.setHeader('content-type', 'text/html');
      return res.end(fs.existsSync(path.join(ROOT,'404.html')) ? fs.readFileSync(path.join(ROOT,'404.html')) : 'Not found');
    }
    res.setHeader('content-type', MIME[path.extname(full)] || 'application/octet-stream');
    res.end(fs.readFileSync(full));
  } catch (e) { res.statusCode = 500; res.end(JSON.stringify({ ok:false, error:String(e.message||e) })); }
});
server.listen(PORT, () => console.log('BPC dev server http://localhost:' + PORT));
