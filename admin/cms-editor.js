/* BPC Theme Editor — left controls, right live preview (postMessage draft). */
(function () {
  'use strict';
  var A = window.BPCAdmin, C = null, me = null, history = [], users = [];
  var $ = function (id) { return document.getElementById(id); };
  var esc = A.esc;
  function status(msg, cls) { var s = $('status'); s.textContent = msg; s.className = cls || ''; }
  function get(path) { return path.split('.').reduce(function (o, k) { return o == null ? o : o[k]; }, C); }
  function set(path, v) {
    var ks = path.split('.'), o = C;
    for (var i = 0; i < ks.length - 1; i++) { if (o[ks[i]] == null) o[ks[i]] = {}; o = o[ks[i]]; }
    o[ks[ks.length - 1]] = v; preview();
  }
  function preview() {
    var f = $('frame');
    if (f.contentWindow) f.contentWindow.postMessage({ type: 'bpc-cms-preview', content: C }, '*');
  }
  var debounce;
  function previewSoon() { clearTimeout(debounce); debounce = setTimeout(preview, 120); }

  function field(label, path, type) {
    var v = get(path);
    if (type === 'checkbox') return '<label><input type="checkbox" data-path="' + path + '" data-type="checkbox" ' + (v ? 'checked' : '') + ' style="width:auto"> ' + label + '</label>';
    if (type === 'color') return '<label>' + label + '</label><input type="color" data-path="' + path + '" value="' + esc(v || '#000000') + '">';
    if (type === 'textarea') return '<label>' + label + '</label><textarea rows="3" data-path="' + path + '">' + esc(v || '') + '</textarea>';
    return '<label>' + label + '</label><input data-path="' + path + '" value="' + esc(v == null ? '' : v) + '">';
  }
  function pair(label, path) {
    return '<label>' + label + '</label><div class="pair"><div><small>EN</small><textarea rows="2" data-path="' + path + '.en">' + esc(get(path + '.en') || '') + '</textarea></div>' +
      '<div><small>ES</small><textarea rows="2" data-path="' + path + '.es">' + esc(get(path + '.es') || '') + '</textarea></div></div>';
  }
  function select(label, path, opts) {
    var v = get(path);
    return '<label>' + label + '</label><select data-path="' + path + '">' + opts.map(function (o) {
      return '<option ' + (o === v ? 'selected' : '') + '>' + o + '</option>'; }).join('') + '</select>';
  }
  function listEditor(title, path, renderItem, blank) {
    var items = get(path) || [];
    return '<div data-list="' + path + '">' + items.map(function (it, i) {
      return '<div class="item">' + renderItem(it, path + '.' + i) +
        '<div class="row" style="margin-top:8px"><button class="chipbtn mini" data-move="' + path + ':' + i + ':-1">↑</button>' +
        '<button class="chipbtn mini" data-move="' + path + ':' + i + ':1">↓</button>' +
        '<button class="chipbtn mini" data-remove="' + path + ':' + i + '">Remove</button></div></div>';
    }).join('') + '<button class="chipbtn" data-add="' + path + '" data-blank=\'' + esc(JSON.stringify(blank)) + '\'>+ Add ' + title + '</button></div>';
  }
  function section(id, title, body, open) {
    return '<details id="sec-' + id + '"' + (open ? ' open' : '') + '><summary>' + title + '</summary><div class="sec">' + body + '</div></details>';
  }

  function render() {
    var prev = $('pageSel').value;
    var pages = Object.keys(C.pages || {}).sort(function (a, b) {
      if (a === 'index') return -1; if (b === 'index') return 1; return a.localeCompare(b); });
    $('pageSel').innerHTML = pages.map(function (p) {
      return '<option value="' + p + '">' + (p === 'index' ? 'Home (index.html)' : p + '.html') + '</option>'; }).join('');
    $('pageSel').value = pages.includes(prev) ? prev : 'index';
    var cur = $('pageSel').value || 'index';
    var page = C.pages[cur] || { strings: [], seo: {} };
    var html = '';
    html += section('theme', '🎨 Theme', 
      field('Primary color', 'theme.colors.primary', 'color') + field('Accent color', 'theme.colors.accent', 'color') +
      field('Background', 'theme.colors.background', 'color') + field('Text color', 'theme.colors.text', 'color') +
      field('Header color', 'theme.colors.header', 'color') +
      select('Display font', 'theme.fonts.display', ['Sora','Inter','Poppins','Montserrat','Playfair Display','Lora','Roboto','Open Sans']) +
      select('Body font', 'theme.fonts.body', ['Inter','Roboto','Open Sans','Lato','Source Sans 3','Sora']) +
      select('Header style', 'theme.headerStyle', ['dark','light']) +
      select('Hero layout', 'theme.heroLayout', ['standard','centered','compact']) +
      select('Button style', 'theme.buttonStyle', ['pill','rounded','square']) +
      field('Logo image URL/path', 'media.logo') + field('Hero image URL (blank = gradient)', 'theme.heroImage') +
      '<label>Upload image (uses Media storage)</label><input type="file" id="imgUpload" accept="image/jpeg,image/png,image/webp">' +
      '<p style="color:var(--muted);font-size:12px">Upload sets hero image. Manage all media in <a href="/admin/media.html">Media</a>.</p>', true);
    html += section('banner', '📣 Announcement bar',
      field('Show announcement bar', 'banner.enabled', 'checkbox') + pair('Text', 'banner.text') + field('Link (optional)', 'banner.link'));
    html += section('header', '🧭 Header / identity',
      field('Practice name', 'identity.name') + field('Phone (display)', 'identity.phone') +
      field('Phone link', 'identity.phoneHref') + pair('Address', 'identity.address') +
      pair('Hours', 'identity.hours') + field('Email', 'identity.email') +
      '<label>Navigation</label>' + listEditor('nav item', 'nav', function (n, p) {
        return pair('Label', p + '.label') + field('Link', p + '.href');
      }, { href: 'index.html', label: { en: '', es: '' }, children: [] }));
    html += section('hero', '🏠 Hero (homepage)',
      pair('Eyebrow', 'hero.eyebrow') + pair('Headline', 'hero.h1') + pair('Lead text', 'hero.lead'));
    html += section('centers', '🩺 Services / centers',
      listEditor('service', 'services', function (s, p) {
        return field('Icon', p + '.icon') + pair('Title', p + '.title') + pair('Description', p + '.desc') + field('Link', p + '.href');
      }, { icon: '✦', title: { en: '', es: '' }, desc: { en: '', es: '' }, href: 'index.html' }));
    html += section('conditions', '📋 Conditions',
      listEditor('condition', 'conditions', function (c, p) { return pair('Condition', p); }, { en: '', es: '' }));
    html += section('physicians', '👨‍⚕️ Doctors / team',
      listEditor('doctor', 'doctors', function (d, p) {
        return pair('Name', p + '.name') + pair('Role', p + '.role') + pair('Note', p + '.note') +
          field('Photo URL/path', p + '.photo') + field('Profile link', p + '.href');
      }, { name: { en: '', es: '' }, role: { en: '', es: '' }, note: { en: '', es: '' }, photo: '', href: 'about.html' }));
    html += section('sections', '🧩 Homepage sections order / show-hide',
      (C.theme.sectionOrder || []).map(function (id, i) {
        var hidden = (C.theme.hiddenSections || []).indexOf(id) >= 0;
        return '<div class="row item"><strong style="color:#fff">' + id + '</strong>' +
          '<button class="chipbtn mini" data-move="theme.sectionOrder:' + i + ':-1">↑</button>' +
          '<button class="chipbtn mini" data-move="theme.sectionOrder:' + i + ':1">↓</button>' +
          '<button class="chipbtn mini" data-hide="' + id + '">' + (hidden ? 'Show' : 'Hide') + '</button></div>';
      }).join(''));
    html += section('footer', '🦶 Footer',
      (C.footer.columns || []).map(function (col, ci) {
        return '<div class="item">' + pair('Column title', 'footer.columns.' + ci + '.title') +
          listEditor('link', 'footer.columns.' + ci + '.links', function (l, p) {
            return pair('Label', p + '.label') + field('Link', p + '.href');
          }, { href: 'index.html', label: { en: '', es: '' } }) + '</div>';
      }).join('') + field('YouTube URL', 'footer.social.youtube') + field('Facebook URL', 'footer.social.facebook') +
      field('Instagram URL', 'footer.social.instagram'));
    html += section('backoffice', '🔐 Back Office button',
      field('Show Back Office login button (header + footer)', 'backOffice.enabled', 'checkbox') +
      pair('Button label', 'backOffice.label') +
      '<p style="color:var(--muted);font-size:12px">Links to /admin/login.html (staff sign-in).</p>');
    html += section('booking', '📅 Booking form',
      field('Booking enabled', 'booking.enabled', 'checkbox') +
      '<p style="color:#fca5a5;font-size:13px">Demo-only until HIPAA/BAA backend decision — forms do not send.</p>' +
      pair('Demo notice', 'booking.notice') + pair('Pricing note', 'booking.note') +
      listEditor('booking service', 'booking.services', function (s, p) {
        return pair('Name', p + '.name') + pair('Description', p + '.desc');
      }, { id: 'svc', name: { en: '', es: '' }, desc: { en: '', es: '' } }));
    html += section('chatbot', '💬 Chat bot',
      field('Chat bot on', 'chatbot.enabled', 'checkbox') + pair('Title', 'chatbot.title') + pair('Greeting', 'chatbot.greeting'));
    html += section('page', '📄 Page text + SEO — ' + cur + '.html',
      field('Page enabled (off = unavailable page)', 'pages.' + cur + '.enabled', 'checkbox') +
      pair('SEO title', 'pages.' + cur + '.seo.title') + pair('SEO description', 'pages.' + cur + '.seo.description') +
      '<p style="color:var(--muted);font-size:12px">Every text on this page, EN left / ES right, in page order.</p>' +
      (page.strings || []).map(function (s, i) {
        return pair('#' + (i + 1) + ' ' + esc((s.en || '').slice(0, 42)), 'pages.' + cur + '.strings.' + i);
      }).join(''));
    $('controls').innerHTML = html;
    bind(); renderHistory(); renderUsers();
    var ro = me && me.role === 'viewer';
    $('saveBtn').disabled = ro; $('publishBtn').disabled = ro;
    if (ro) status('Viewer role: read-only. You can preview but not save/publish.', 'err');
  }

  function bind() {
    document.querySelectorAll('[data-path]').forEach(function (el) {
      el.addEventListener('input', function () {
        set(el.getAttribute('data-path'), el.getAttribute('data-type') === 'checkbox' ? el.checked : el.value);
      });
    });
    document.querySelectorAll('[data-move]').forEach(function (b) {
      b.addEventListener('click', function () {
        var parts = b.getAttribute('data-move').split(':'), path = parts[0], i = +parts[1], d = +parts[2];
        var arr = get(path), j = i + d;
        if (j < 0 || j >= arr.length) return;
        var t = arr[i]; arr[i] = arr[j]; arr[j] = t; render(); preview();
      });
    });
    document.querySelectorAll('[data-remove]').forEach(function (b) {
      b.addEventListener('click', function () {
        var parts = b.getAttribute('data-remove').split(':');
        get(parts[0]).splice(+parts[1], 1); render(); preview();
      });
    });
    document.querySelectorAll('[data-add]').forEach(function (b) {
      b.addEventListener('click', function () {
        get(b.getAttribute('data-add')).push(JSON.parse(b.getAttribute('data-blank')));
        render(); preview();
      });
    });
    document.querySelectorAll('[data-hide]').forEach(function (b) {
      b.addEventListener('click', function () {
        var id = b.getAttribute('data-hide'), h = C.theme.hiddenSections || (C.theme.hiddenSections = []);
        var i = h.indexOf(id); if (i >= 0) h.splice(i, 1); else h.push(id);
        render(); preview();
      });
    });
    var up = $('imgUpload');
    if (up) up.addEventListener('change', uploadImage);
  }

  async function uploadImage(e) {
    var file = e.target.files[0]; if (!file) return;
    status('Uploading image…');
    try {
      var tok = await A.api('/api/bpc-media?action=token&type=other&name=' + encodeURIComponent(file.name) + '&mime=' + encodeURIComponent(file.type));
      var mod = await import('https://esm.sh/@vercel/blob@2.8.0/client');
      var blob = await mod.put(tok.pathname, file, { access: 'private', token: tok.token, contentType: file.type });
      await A.api('/api/bpc-media', { method: 'POST', body: JSON.stringify({
        type: 'other', title_en: file.name, title_es: file.name, desc_en: 'Theme editor image', desc_es: 'Imagen del editor',
        category: 'theme', url: blob.url, pathname: tok.pathname, contentType: file.type, size: file.size }) });
      set('theme.heroImage', '/api/bpc-media-public?file=' + encodeURIComponent(tok.pathname)); render(); preview();
      status('Image uploaded and set as hero image. Save draft / Publish to keep.', 'ok');
    } catch (err) { status('Upload failed: ' + (err.code || err.message) + ' (media storage may not be configured locally)', 'err'); }
  }

  function renderHistory() {
    $('history').innerHTML = history.length ? history.map(function (h) {
      return '<div class="item"><div style="color:#fff">' + esc(h.note) + '</div><small style="color:var(--muted)">' +
        esc(new Date(h.at).toLocaleString()) + ' · ' + esc(h.by) + '</small><br>' +
        '<button class="chipbtn mini" data-rollback="' + h.id + '">Rollback to this</button></div>';
    }).join('') : '<p style="color:var(--muted)">No publishes yet.</p>';
    document.querySelectorAll('[data-rollback]').forEach(function (b) {
      b.addEventListener('click', function () {
        if (!confirm('Rollback published site to this version?')) return;
        A.api('/api/bpc-content', { method: 'POST', body: JSON.stringify({ action: 'rollback', id: b.getAttribute('data-rollback') }) })
          .then(load).then(function () { status('Rolled back. Public site restored.', 'ok'); })
          .catch(function (e) { status('Rollback failed: ' + e.code, 'err'); });
      });
    });
  }
  function renderUsers() {
    var el = $('users');
    if (!me || me.role !== 'owner') { el.innerHTML = '<p style="color:var(--muted)">Owner only. Your role: ' + esc(me ? me.role : '') + '</p>'; return; }
    el.innerHTML = users.map(function (u) {
      return '<div class="item row"><strong style="color:#fff">' + esc(u.username) + '</strong>' +
        '<select data-role="' + esc(u.username) + '">' + ['owner','editor','viewer'].map(function (r) {
          return '<option ' + (r === u.role ? 'selected' : '') + '>' + r + '</option>'; }).join('') + '</select>' +
        '<button class="chipbtn mini" data-deluser="' + esc(u.username) + '">Remove</button></div>';
    }).join('') +
      '<label>New username</label><input id="nu-name"><label>Password (min 8)</label>' +
      '<div class="row"><input id="nu-pass" type="password"><button class="chipbtn mini" id="nu-eye" type="button">👁</button></div>' +
      '<label>Role</label><select id="nu-role"><option>editor</option><option>viewer</option><option>owner</option></select>' +
      '<button class="btn btn-primary btn-sm" id="nu-add" style="margin-top:10px;width:auto">Add user</button>';
    $('nu-eye').addEventListener('click', function () {
      var p = $('nu-pass'); p.type = p.type === 'password' ? 'text' : 'password'; });
    $('nu-add').addEventListener('click', function () {
      A.api('/api/bpc-content', { method: 'POST', body: JSON.stringify({ action: 'addUser',
        username: $('nu-name').value, password: $('nu-pass').value, role: $('nu-role').value }) })
        .then(function (d) { users = d.users; renderUsers(); status('User added.', 'ok'); })
        .catch(function (e) { status('Add user failed: ' + e.code, 'err'); });
    });
    document.querySelectorAll('[data-deluser]').forEach(function (b) {
      b.addEventListener('click', function () {
        if (!confirm('Remove user ' + b.getAttribute('data-deluser') + '?')) return;
        A.api('/api/bpc-content', { method: 'POST', body: JSON.stringify({ action: 'removeUser', username: b.getAttribute('data-deluser') }) })
          .then(function (d) { users = d.users; renderUsers(); status('User removed.', 'ok'); })
          .catch(function (e) { status('Remove failed: ' + e.code, 'err'); });
      });
    });
    document.querySelectorAll('[data-role]').forEach(function (s) {
      s.addEventListener('change', function () {
        A.api('/api/bpc-content', { method: 'POST', body: JSON.stringify({ action: 'setRole', username: s.getAttribute('data-role'), role: s.value }) })
          .then(function (d) { users = d.users; status('Role updated.', 'ok'); })
          .catch(function (e) { status('Role change failed: ' + e.code, 'err'); load(); });
      });
    });
  }

  function loadFrame() {
    var p = $('pageSel').value || 'index';
    $('frame').src = '/' + p + '.html?cms-preview=1';
  }
  function load() {
    return A.api('/api/bpc-content?admin=1').then(function (d) {
      me = d.me; C = d.draft; history = d.history || []; users = d.users || [];
      if (!C.backOffice) C.backOffice = { enabled: true, label: { en: 'Back Office', es: 'Oficina' } };
      $('who').textContent = 'Signed in: ' + me.user + ' · role: ' + me.role;
      render(); loadFrame();
      status('Draft loaded. Changes preview instantly; Publish makes them live.');
    }).catch(function (e) { if (e.message !== 'auth') status('Load failed: ' + e.code, 'err'); });
  }

  $('pageSel').addEventListener('change', function () { render(); loadFrame(); });
  document.querySelectorAll('.dev').forEach(function (b) {
    b.addEventListener('click', function () {
      document.querySelectorAll('.dev').forEach(function (x) { x.classList.remove('on'); });
      b.classList.add('on'); $('frame').style.width = b.getAttribute('data-w');
    });
  });
  $('frame').addEventListener('load', preview);
  window.addEventListener('message', function (e) {
    if (!e.data) return;
    if (e.data.type === 'bpc-cms-ready') preview();
    if (e.data.type === 'bpc-cms-click') {
      var map = { hero: 'hero', centers: 'centers', physicians: 'physicians', conditions: 'conditions',
        header: 'header', footer: 'footer', banner: 'banner' };
      var target = $( 'sec-' + (map[e.data.section] || 'page'));
      if (target) { target.open = true; target.scrollIntoView({ behavior: 'smooth' }); }
    }
  });
  $('saveBtn').addEventListener('click', function () {
    A.api('/api/bpc-content', { method: 'POST', body: JSON.stringify({ action: 'save', content: C }) })
      .then(function () { status('Draft saved. Public site unchanged until Publish.', 'ok'); })
      .catch(function (e) { status('Save failed: ' + e.code, 'err'); });
  });
  $('publishBtn').addEventListener('click', function () {
    if (!confirm('Publish to the live public website now?')) return;
    A.api('/api/bpc-content', { method: 'POST', body: JSON.stringify({ action: 'publish', content: C, note: 'Publish from theme editor' }) })
      .then(load).then(function () { status('Published. Public site is live with these changes.', 'ok'); })
      .catch(function (e) { status('Publish failed: ' + e.code, 'err'); });
  });
  $('resetBtn').addEventListener('click', function () {
    if (!confirm('Reset to default theme/content? Current version stays in history.')) return;
    A.api('/api/bpc-content', { method: 'POST', body: JSON.stringify({ action: 'reset' }) })
      .then(load).then(function () { status('Reset to default.', 'ok'); })
      .catch(function (e) { status('Reset failed: ' + e.code, 'err'); });
  });
  $('logoutBtn').addEventListener('click', A.logout);
  load();
})();
