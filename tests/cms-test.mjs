// CMS green tests against local dev server. Run: node tests/cms-test.mjs
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const PORT = 8799, BASE = 'http://localhost:' + PORT;
const stateFile = '/tmp/bpc-cms-test-state.json';
try { fs.unlinkSync(stateFile); } catch {}
const env = { ...process.env, BPC_ADMIN_USER:'owner1', BPC_ADMIN_PASS:'owner-pass-123',
  BPC_ADMIN_SECRET:'test-secret-0123456789', BPC_CMS_STATE_FILE: stateFile };
delete env.BLOB_READ_WRITE_TOKEN;
const srv = spawn('node', ['tools/dev-server.mjs', String(PORT)], { cwd: ROOT, env, stdio: 'pipe' });
let fails = 0;
const ok = (name, cond, extra='') => { console.log((cond?'PASS':'FAIL')+' '+name+(extra?' '+extra:'')); if(!cond) fails++; };
const wait = ms => new Promise(r=>setTimeout(r,ms));
async function req(p, opts={}) {
  const r = await fetch(BASE+p, { redirect:'manual', ...opts,
    headers:{ 'content-type':'application/json', ...(opts.cookie?{cookie:opts.cookie}:{}) } });
  const text = await r.text(); let data=null; try{data=JSON.parse(text)}catch{}
  return { status:r.status, data, text, cookie:(r.headers.get('set-cookie')||'').split(';')[0] };
}
try {
  await wait(700);
  // pages 200
  const pages = fs.readdirSync(ROOT).filter(f=>f.endsWith('.html'))
    .concat(fs.readdirSync(path.join(ROOT,'guides')).map(f=>'guides/'+f));
  let bad=[]; for (const p of pages){ const r=await req('/'+p); if(r.status!==200) bad.push(p+':'+r.status); }
  ok('all public pages 200 ('+pages.length+')', bad.length===0, bad.join(','));
  for (const p of ['/admin/login.html','/admin/cms.html','/assets/js/cms.js','/admin/cms-editor.js']){
    const r=await req(p); ok('GET '+p, r.status===200);
  }
  // public content = seed phone
  let r = await req('/api/bpc-content');
  ok('public content phone seed', r.data.content.identity.phone==='(617) 361-2166');
  ok('public content has pages/strings', Object.keys(r.data.content.pages).length>=29);
  // unauth admin blocked
  r = await req('/api/bpc-content?admin=1'); ok('admin API unauth 401', r.status===401);
  // owner login
  r = await req('/api/bpc-login',{method:'POST',body:JSON.stringify({username:'owner1',password:'wrong'})});
  ok('wrong password 401', r.status===401);
  r = await req('/api/bpc-login',{method:'POST',body:JSON.stringify({username:'owner1',password:'owner-pass-123'})});
  ok('owner login + role', r.status===200 && r.data.role==='owner');
  const owner = r.cookie;
  r = await req('/api/bpc-content?admin=1',{cookie:owner});
  ok('owner loads draft', r.status===200 && !!r.data.draft && r.data.me.role==='owner');
  const draft = r.data.draft;
  // edit phone + banner, save draft -> public unchanged
  draft.identity.phone = '(617) 555-0199';
  draft.banner = { enabled:true, text:{en:'TEST BANNER',es:'AVISO DE PRUEBA'}, link:'' };
  draft.theme.colors.primary = '#123456';
  r = await req('/api/bpc-content',{method:'POST',cookie:owner,body:JSON.stringify({action:'save',content:draft})});
  ok('save draft', r.status===200);
  r = await req('/api/bpc-content');
  ok('draft does not leak to public', r.data.content.identity.phone==='(617) 361-2166');
  // publish -> public shows new phone/banner/theme
  r = await req('/api/bpc-content',{method:'POST',cookie:owner,body:JSON.stringify({action:'publish',content:draft,note:'test publish'})});
  ok('publish', r.status===200);
  r = await req('/api/bpc-content');
  ok('published phone live', r.data.content.identity.phone==='(617) 555-0199');
  ok('published banner live', r.data.content.banner.enabled && r.data.content.banner.text.en==='TEST BANNER');
  ok('published theme live', r.data.content.theme.colors.primary==='#123456');
  ok('backOffice button survives publish', r.data.content.backOffice?.enabled===true && r.data.content.backOffice.label.en==='Back Office' && r.data.content.backOffice.label.es==='Oficina');
  r = await req('/'); ok('static footer Back Office -> login', r.text.includes('href="/admin/login.html" data-en="Back Office" data-es="Oficina"'));
  r = await req('/assets/js/cms.js'); ok('renderer injects header+footer button', r.text.includes('bpc-backoffice-btn') && r.text.includes('/admin/login.html'));
  // add viewer + editor
  r = await req('/api/bpc-content',{method:'POST',cookie:owner,body:JSON.stringify({action:'addUser',username:'viewer1',password:'viewer-pass-123',role:'viewer'})});
  ok('owner adds viewer', r.status===200);
  r = await req('/api/bpc-login',{method:'POST',body:JSON.stringify({username:'viewer1',password:'viewer-pass-123'})});
  ok('viewer logs in', r.status===200 && r.data.role==='viewer');
  const viewer = r.cookie;
  r = await req('/api/bpc-content',{method:'POST',cookie:viewer,body:JSON.stringify({action:'publish',content:draft})});
  ok('viewer cannot publish 403', r.status===403);
  r = await req('/api/bpc-content',{method:'POST',cookie:viewer,body:JSON.stringify({action:'save',content:draft})});
  ok('viewer cannot save 403', r.status===403);
  r = await req('/api/bpc-content',{method:'POST',cookie:viewer,body:JSON.stringify({action:'addUser',username:'x1',password:'password123',role:'editor'})});
  ok('viewer cannot add user 403', r.status===403);
  // rollback restores seed phone
  r = await req('/api/bpc-content?admin=1',{cookie:owner});
  const hist = r.data.history; ok('history snapshot exists', hist.length>=1);
  r = await req('/api/bpc-content',{method:'POST',cookie:owner,body:JSON.stringify({action:'rollback',id:hist[0].id})});
  ok('rollback', r.status===200);
  r = await req('/api/bpc-content');
  ok('rollback restored phone', r.data.content.identity.phone==='(617) 361-2166');
  ok('rollback banner off', !r.data.content.banner.enabled);
  // remove user
  r = await req('/api/bpc-content',{method:'POST',cookie:owner,body:JSON.stringify({action:'removeUser',username:'viewer1'})});
  ok('owner removes viewer', r.status===200);
  r = await req('/api/bpc-login',{method:'POST',body:JSON.stringify({username:'viewer1',password:'viewer-pass-123'})});
  ok('removed viewer cannot login', r.status===401);
  // passwords hashed at rest
  const raw = fs.readFileSync(stateFile,'utf8');
  ok('no plaintext passwords in store', !raw.includes('owner-pass-123') && !raw.includes('viewer-pass-123'));
} finally { srv.kill(); }
console.log(fails===0 ? 'ALL CMS TESTS PASS' : fails+' FAILURES');
process.exit(fails?1:0);
