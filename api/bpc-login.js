// BPC Back Office sign-in — multi-user (owner/editor/viewer), scrypt passwords.
// Env: BPC_ADMIN_USER / BPC_ADMIN_PASS seed the first owner; BPC_ADMIN_SECRET signs cookie.
import { json, loadState, ensureOwner, verifyPassword, makeSessionCookie } from './_cms.js';

export default async function handler(req, res) {
  if (req.method !== 'POST') return json(res, { ok: false }, 405);
  if (!process.env.BPC_ADMIN_SECRET) return json(res, { ok: false }, 500);
  const { username, password } = req.body || {};
  if (!username || !password || !/^[A-Za-z0-9_-]{1,64}$/.test(String(username).trim()))
    return json(res, { ok: false }, 401);
  try {
    const state = await ensureOwner(await loadState());
    const user = state.users.find(u => u.username === String(username).trim());
    if (!user || !verifyPassword(password, user.salt, user.hash))
      return json(res, { ok: false }, 401);
    res.setHeader('Set-Cookie', makeSessionCookie(user.username, user.role));
    return json(res, { ok: true, user: user.username, role: user.role });
  } catch { return json(res, { ok: false }, 500); }
}
