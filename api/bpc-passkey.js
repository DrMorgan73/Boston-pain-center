// BPC Back Office passkey (WebAuthn) — IEC credentials standard
// (DrMorgan, Dec 13 2026): passkey (Face / fingerprint) MFA beside
// password + forgot password.
//
// Env: BPC_ADMIN_USER, BPC_ADMIN_SECRET (existing), plus
// BPC_PASSKEY = {"credentialId":"...","publicKey":"<SPKI DER b64url>","alg":-7}
// Registration is gated by the existing bpc_session cookie and returns
// the BPC_PASSKEY value for the operator to set in Vercel env — there
// is no user database. Challenges are stateless HMAC tokens keyed by
// BPC_ADMIN_SECRET. User verification (UV flag) is required.
import crypto from 'node:crypto';

const HOSTS = ['boston-pain-center.vercel.app', 'localhost', '127.0.0.1'];
const json = (res, obj, status = 200) => {
  res.status(status).setHeader('content-type', 'application/json');
  res.end(JSON.stringify(obj));
};
const b64url = (buf) => Buffer.from(buf).toString('base64url');
function unb64url(s) {
  if (typeof s !== 'string' || !/^[A-Za-z0-9_-]+$/.test(s)) throw new Error('Malformed value.');
  return Buffer.from(s, 'base64url');
}
function secret() {
  const s = process.env.BPC_ADMIN_SECRET || '';
  if (!s) throw new Error('Back Office is not configured.');
  return s;
}
function issueChallenge(purpose) {
  const body = `${purpose}.${Date.now() + 5 * 60 * 1000}.${b64url(crypto.randomBytes(24))}`;
  const sig = crypto.createHmac('sha256', secret()).update(body).digest('base64url');
  return `${body}.${sig}`;
}
function checkChallenge(challenge, purpose) {
  const parts = String(challenge || '').split('.');
  if (parts.length !== 4) throw new Error('Invalid challenge.');
  const body = parts.slice(0, 3).join('.');
  const expected = crypto.createHmac('sha256', secret()).update(body).digest('base64url');
  const a = Buffer.from(parts[3]), b = Buffer.from(expected);
  if (a.length !== b.length || !crypto.timingSafeEqual(a, b)) throw new Error('Invalid challenge.');
  if (parts[0] !== purpose || Number(parts[1]) <= Date.now()) throw new Error('Challenge expired. Try again.');
}
function rpContext(req) {
  const host = String(req.headers.host || '').toLowerCase().replace(/:\d+$/, '');
  if (!HOSTS.includes(host)) throw new Error('Passkeys are available on the BPC site only.');
  const isLocal = host === 'localhost' || host === '127.0.0.1';
  const origin = req.headers.origin;
  if (origin) {
    const url = new URL(origin);
    if (url.hostname.toLowerCase() !== host) throw new Error('Origin mismatch.');
    if (url.protocol !== 'https:' && !(isLocal && url.protocol === 'http:'))
      throw new Error('Passkeys require a secure origin.');
    return { rpId: host, origin: url.origin };
  }
  return { rpId: host, origin: `${isLocal ? 'http' : 'https'}://${host}` };
}
function parseClientData(buf, type, origin, purpose) {
  let data;
  try { data = JSON.parse(buf.toString('utf8')); } catch { throw new Error('Malformed response.'); }
  if (data.type !== type) throw new Error('Unexpected response type.');
  if (data.origin !== origin) throw new Error('Origin mismatch.');
  checkChallenge(data.challenge, purpose);
}
function parseAuthData(buf, rpId) {
  if (buf.length < 37) throw new Error('Malformed authenticator data.');
  const expected = crypto.createHash('sha256').update(rpId).digest();
  if (!crypto.timingSafeEqual(buf.subarray(0, 32), expected)) throw new Error('RP ID mismatch.');
  const flags = buf[32];
  if (!(flags & 0x01)) throw new Error('User presence required.');
  if (!(flags & 0x04)) throw new Error('Face / fingerprint verification is required.');
  if (flags & 0x40) {
    if (buf.length < 55) throw new Error('Malformed attested data.');
    const len = buf.readUInt16BE(53);
    if (!len || 55 + len > buf.length) throw new Error('Malformed credential id.');
    return Buffer.from(buf.subarray(55, 55 + len));
  }
  return null;
}
function storedPasskey() {
  try {
    const p = JSON.parse(process.env.BPC_PASSKEY || '');
    if (p.credentialId && p.publicKey) return p;
  } catch { /* none */ }
  return null;
}
function validSession(req) {
  const cookie = String(req.headers.cookie || '');
  const m = cookie.match(/(?:^|;\s*)bpc_session=([^;]+)/);
  if (!m) return false;
  const [user, exp, sig] = decodeURIComponent(m[1]).split('.');
  if (!user || !exp || !sig || Number(exp) * 1000 <= Date.now()) return false;
  const expected = crypto.createHmac('sha256', secret()).update(`${user}.${exp}`).digest('hex');
  const a = Buffer.from(sig), b = Buffer.from(expected);
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

export default function handler(req, res) {
  if (req.method !== 'POST') return json(res, { ok: false }, 405);
  const body = req.body || {};
  try {
    const rp = rpContext(req);
    if (body.action === 'options-login') {
      const stored = storedPasskey();
      return json(res, {
        challenge: issueChallenge('login'), rpId: rp.rpId,
        allowCredentials: stored ? [{ id: stored.credentialId, type: 'public-key' }] : [],
        registered: Boolean(stored),
      });
    }
    if (body.action === 'verify-login') {
      const stored = storedPasskey();
      if (!stored) throw new Error('No passkey is registered yet. Sign in with username and password, then register a passkey in the Back Office.');
      if (body.credentialId !== stored.credentialId) throw new Error('Unknown passkey.');
      const authData = unb64url(body.authenticatorData);
      const clientData = unb64url(body.clientDataJSON);
      const signature = unb64url(body.signature);
      parseClientData(clientData, 'webauthn.get', rp.origin, 'login');
      parseAuthData(authData, rp.rpId);
      const signed = Buffer.concat([authData, crypto.createHash('sha256').update(clientData).digest()]);
      const key = crypto.createPublicKey({ key: unb64url(stored.publicKey), format: 'der', type: 'spki' });
      if (!crypto.verify('sha256', signed, key, signature)) throw new Error('Passkey verification failed.');
      const user = (process.env.BPC_ADMIN_USER || '').trim();
      if (!user) throw new Error('Back Office is not configured.');
      const exp = Math.floor(Date.now() / 1000) + 7 * 24 * 3600;
      const sig = crypto.createHmac('sha256', secret()).update(`${user}.${exp}`).digest('hex');
      res.setHeader('Set-Cookie', `bpc_session=${user}.${exp}.${sig}; Path=/; Max-Age=604800; HttpOnly; SameSite=Lax; Secure`);
      return json(res, { ok: true });
    }
    if (body.action === 'options-register') {
      if (!validSession(req)) return json(res, { error: 'Sign in first.' }, 401);
      return json(res, {
        challenge: issueChallenge('register'), rpId: rp.rpId,
        userId: b64url(Buffer.from('bpc-staff')),
      });
    }
    if (body.action === 'verify-register') {
      if (!validSession(req)) return json(res, { error: 'Sign in first.' }, 401);
      const att = unb64url(body.attestationObject);
      const clientData = unb64url(body.clientDataJSON);
      parseClientData(clientData, 'webauthn.create', rp.origin, 'register');
      const rpHash = crypto.createHash('sha256').update(rp.rpId).digest();
      const at = att.indexOf(rpHash);
      if (at < 0) throw new Error('Authenticator data not found.');
      const credentialId = parseAuthData(att.subarray(at), rp.rpId);
      if (!credentialId) throw new Error('No credential in response.');
      if (!body.publicKey) throw new Error('Browser did not provide a public key.');
      const spki = unb64url(body.publicKey);
      crypto.createPublicKey({ key: spki, format: 'der', type: 'spki' });
      const credential = { credentialId: b64url(credentialId), publicKey: b64url(spki), alg: body.alg ?? -7 };
      return json(res, { ok: true, bpcPasskeyEnv: JSON.stringify(credential) });
    }
    return json(res, { error: 'Unknown action.' }, 400);
  } catch (e) {
    return json(res, { error: e.message || 'Passkey failed.' }, 401);
  }
}
