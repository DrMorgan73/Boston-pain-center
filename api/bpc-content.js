// BPC CMS content API.
//   GET  (public)            -> { ok, content: published }
//   GET  ?admin=1 (session)  -> { ok, me, draft, published, history:[meta], users? (owner) }
//   POST {action:'save', content}        editor+  save draft
//   POST {action:'publish', content?}    editor+  publish (draft or given), snapshot history
//   POST {action:'rollback', id}         editor+  restore history snapshot as published+draft
//   POST {action:'reset'}                owner    draft+published = seed default theme/content
//   POST {action:'addUser', username, password, role}  owner
//   POST {action:'removeUser', username}               owner (not self, not last owner)
//   POST {action:'setRole', username, role}            owner
// Viewer: read-only. Forms/intake untouched (demo-only until BAA decision).
import crypto from 'node:crypto';
import { json, sessionFrom, loadState, saveState, ensureOwner, seedContent,
         hashPassword, publicUser, ROLES } from './_cms.js';

const canEdit = s => s && (s.role === 'owner' || s.role === 'editor');

export default async function handler(req, res) {
  try {
    let state = await ensureOwner(await loadState());
    const session = sessionFrom(req);

    if (req.method === 'GET' && !(req.query && req.query.admin)) {
      return json(res, { ok: true, content: state.published });
    }
    if (!session) return json(res, { ok: false, error: 'auth' }, 401);

    if (req.method === 'GET') {
      return json(res, { ok: true, me: session, draft: state.draft, published: state.published,
        history: state.history.map(h => ({ id: h.id, at: h.at, by: h.by, note: h.note })),
        users: session.role === 'owner' ? state.users.map(publicUser) : undefined });
    }
    if (req.method !== 'POST') return json(res, { ok: false, error: 'method' }, 405);
    const b = req.body || {};
    const action = b.action;

    if (action === 'save' || action === 'publish' || action === 'rollback') {
      if (!canEdit(session)) return json(res, { ok: false, error: 'forbidden_viewer' }, 403);
    }
    if (['reset', 'addUser', 'removeUser', 'setRole'].includes(action) && session.role !== 'owner')
      return json(res, { ok: false, error: 'forbidden_owner_only' }, 403);

    if (action === 'save') {
      if (!b.content || typeof b.content !== 'object') return json(res, { ok: false, error: 'no_content' }, 400);
      state.draft = b.content;
      await saveState(state);
      return json(res, { ok: true, savedAt: new Date().toISOString() });
    }
    if (action === 'publish') {
      const content = (b.content && typeof b.content === 'object') ? b.content : state.draft;
      state.history.unshift({ id: crypto.randomUUID(), at: new Date().toISOString(),
        by: session.user, note: String(b.note || 'Publish').slice(0, 200), content: state.published });
      state.history = state.history.slice(0, 30);
      state.published = content; state.draft = content;
      await saveState(state);
      return json(res, { ok: true, publishedAt: new Date().toISOString() });
    }
    if (action === 'rollback') {
      const hit = state.history.find(h => h.id === b.id);
      if (!hit) return json(res, { ok: false, error: 'not_found' }, 404);
      state.history.unshift({ id: crypto.randomUUID(), at: new Date().toISOString(),
        by: session.user, note: 'Before rollback', content: state.published });
      state.published = hit.content; state.draft = hit.content;
      await saveState(state);
      return json(res, { ok: true });
    }
    if (action === 'reset') {
      state.history.unshift({ id: crypto.randomUUID(), at: new Date().toISOString(),
        by: session.user, note: 'Before reset to default', content: state.published });
      const seed = seedContent();
      state.published = seed; state.draft = seed;
      await saveState(state);
      return json(res, { ok: true });
    }
    if (action === 'addUser') {
      const username = String(b.username || '').trim();
      const password = String(b.password || '');
      const role = String(b.role || 'viewer');
      if (!/^[A-Za-z0-9_-]{2,64}$/.test(username)) return json(res, { ok: false, error: 'bad_username' }, 400);
      if (password.length < 8) return json(res, { ok: false, error: 'weak_password' }, 400);
      if (!ROLES.includes(role)) return json(res, { ok: false, error: 'bad_role' }, 400);
      if (state.users.some(u => u.username === username)) return json(res, { ok: false, error: 'user_exists' }, 409);
      state.users.push({ username, role, ...hashPassword(password), createdAt: new Date().toISOString() });
      await saveState(state);
      return json(res, { ok: true, users: state.users.map(publicUser) });
    }
    if (action === 'removeUser') {
      const username = String(b.username || '');
      if (username === session.user) return json(res, { ok: false, error: 'cannot_remove_self' }, 400);
      const target = state.users.find(u => u.username === username);
      if (!target) return json(res, { ok: false, error: 'not_found' }, 404);
      if (target.role === 'owner' && state.users.filter(u => u.role === 'owner').length <= 1)
        return json(res, { ok: false, error: 'last_owner' }, 400);
      state.users = state.users.filter(u => u.username !== username);
      await saveState(state);
      return json(res, { ok: true, users: state.users.map(publicUser) });
    }
    if (action === 'setRole') {
      const target = state.users.find(u => u.username === b.username);
      if (!target || !ROLES.includes(b.role)) return json(res, { ok: false, error: 'bad_request' }, 400);
      if (target.role === 'owner' && b.role !== 'owner' &&
          state.users.filter(u => u.role === 'owner').length <= 1)
        return json(res, { ok: false, error: 'last_owner' }, 400);
      target.role = b.role;
      await saveState(state);
      return json(res, { ok: true, users: state.users.map(publicUser) });
    }
    return json(res, { ok: false, error: 'bad_action' }, 400);
  } catch (e) {
    return json(res, { ok: false, error: 'failed', detail: String(e && e.message || e).slice(0, 200) }, 500);
  }
}
