/* Boston Pain Center — CMS runtime renderer.
   Fetches published content from /api/bpc-content and applies it over the static
   HTML. If the API is down, static HTML (current content) stays — site never breaks.
   Preview mode (?cms-preview=1, inside theme editor iframe): receives draft
   content via postMessage, applies instantly, click-to-edit section reporting. */
(function () {
  'use strict';
  var preview = /[?&]cms-preview=1/.test(location.search);
  var slug = location.pathname.replace(/^\//, '').replace(/\.html$/, '') || 'index';
  if (slug === '' || slug.endsWith('/')) slug = 'index';
  var SECTION_IDS = ['hero', 'centers', 'physicians', 'conditions', 'why', 'learn', 'cta'];

  function lang() { return document.documentElement.getAttribute('lang') === 'en' ? 'en' : 'es'; }
  function pick(o) { if (!o) return ''; return typeof o === 'string' ? o : (o[lang()] || o.en || o.es || ''); }
  function esc(s) { return String(s == null ? '' : s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;'); }

  function tagSections() {
    var main = document.getElementById('main');
    if (!main) return [];
    var secs = [];
    Array.prototype.forEach.call(main.children, function (el, i) {
      var id = (slug === 'index' && SECTION_IDS[i]) ? SECTION_IDS[i] : ('section-' + (i + 1));
      el.setAttribute('data-cms-section', id);
      secs.push(el);
    });
    var header = document.querySelector('.site-header');
    if (header) header.setAttribute('data-cms-section', 'header');
    var footer = document.querySelector('.site-footer');
    if (footer) footer.setAttribute('data-cms-section', 'footer');
    return secs;
  }

  function applyTheme(t) {
    if (!t) return;
    var r = document.documentElement.style, c = t.colors || {};
    if (c.primary) { r.setProperty('--gold', c.primary); r.setProperty('--teal', c.primary); }
    if (c.accent) r.setProperty('--gold-bright', c.accent);
    if (c.background) { r.setProperty('--ivory', c.background); document.body.style.background = c.background; }
    if (c.text) r.setProperty('--ink', c.text);
    if (c.header) { r.setProperty('--navy-900', c.header); }
    if (t.fonts) {
      if (t.fonts.display) r.setProperty('--font-display', '"' + t.fonts.display + '",sans-serif');
      if (t.fonts.body) r.setProperty('--font-body', '"' + t.fonts.body + '",sans-serif');
      var fonts = [t.fonts.display, t.fonts.body].filter(Boolean)
        .map(function (f) { return 'family=' + encodeURIComponent(f) + ':wght@400;600;700;800'; }).join('&');
      if (fonts && !document.getElementById('cms-fonts')) {
        var l = document.createElement('link'); l.id = 'cms-fonts'; l.rel = 'stylesheet';
        l.href = 'https://fonts.googleapis.com/css2?' + fonts + '&display=swap';
        document.head.appendChild(l);
      }
    }
    var style = document.getElementById('cms-theme-style') || document.createElement('style');
    style.id = 'cms-theme-style';
    var css = '';
    if (t.buttonStyle === 'square') css += '.btn{border-radius:6px!important}';
    if (t.buttonStyle === 'rounded') css += '.btn{border-radius:14px!important}';
    if (t.headerStyle === 'light') css += '.site-header{background:#fff!important}.main-nav a,.main-nav .nav-parent{color:#1b2c42!important}.header-top{background:#eef3f7!important;color:#33475e!important}';
    if (t.heroLayout === 'centered') css += '.hero{text-align:center}.hero .lead{margin-left:auto;margin-right:auto}.hero-ctas,.hero-badges{justify-content:center}';
    if (t.heroLayout === 'compact') css += '.hero{padding:44px 0 38px!important}';
    if (t.heroImage && slug === 'index') css += '.hero{background-image:linear-gradient(rgba(5,14,28,.72),rgba(5,14,28,.72)),url("' + t.heroImage.replace(/"/g,'') + '")!important;background-size:cover!important;background-position:center!important}';
    style.textContent = css;
    document.head.appendChild(style);
    // section order + hide (homepage)
    if (slug === 'index') {
      var main = document.getElementById('main');
      var byId = {};
      Array.prototype.forEach.call(main.children, function (el) { byId[el.getAttribute('data-cms-section')] = el; });
      (t.sectionOrder || []).forEach(function (id) { if (byId[id]) main.appendChild(byId[id]); });
      Object.keys(byId).forEach(function (id) {
        byId[id].style.display = (t.hiddenSections || []).indexOf(id) >= 0 ? 'none' : '';
      });
    }
  }

  function applyContent(C) {
    if (!C || typeof C !== 'object') return;
    window.__BPC_CMS__ = C;
    tagSections();
    applyTheme(C.theme);
    var page = (C.pages || {})[slug];
    if (page && page.enabled === false && slug !== 'index') {
      document.body.innerHTML = '<main style="max-width:640px;margin:80px auto;padding:24px;font-family:sans-serif">' +
        '<h1>Boston Pain Center</h1><p>' + (lang() === 'es' ? 'Esta página no está disponible temporalmente.' : 'This page is temporarily unavailable.') +
        '</p><p><a href="/index.html">' + (lang() === 'es' ? 'Inicio' : 'Home') + '</a></p></main>';
      return;
    }
    // 1) every bilingual string on the page, in DOM order
    if (page && page.strings) {
      var els = document.querySelectorAll('[data-en]');
      page.strings.forEach(function (s, i) {
        var el = els[i]; if (!el || !s) return;
        el.setAttribute('data-en', s.en || ''); el.setAttribute('data-es', s.es || '');
        el.textContent = pick(s);
      });
      var phs = document.querySelectorAll('[data-en-ph]');
      (page.placeholders || []).forEach(function (s, i) {
        var el = phs[i]; if (!el) return;
        el.setAttribute('data-en-ph', s.en || ''); el.setAttribute('data-es-ph', s.es || '');
        el.setAttribute('placeholder', pick(s));
      });
      if (page.seo) {
        if (page.seo.title) document.title = pick(page.seo.title);
        var md = document.querySelector('meta[name="description"]');
        if (md && page.seo.description) md.setAttribute('content', pick(page.seo.description));
      }
    }
    // 2) identity: phone / address / hours everywhere
    var idn = C.identity || {};
    if (idn.phone) document.querySelectorAll('a[href^="tel:+"]').forEach(function (a) {
      a.textContent = idn.phone; if (idn.phoneHref) a.setAttribute('href', idn.phoneHref);
    });
    // 3) announcement banner
    var old = document.getElementById('cms-banner'); if (old) old.remove();
    if (C.banner && C.banner.enabled && pick(C.banner.text)) {
      var bar = document.createElement('div'); bar.id = 'cms-banner';
      bar.setAttribute('data-cms-section', 'banner');
      bar.style.cssText = 'background:var(--gold,#0B87AF);color:#fff;text-align:center;padding:10px 16px;font-weight:600';
      bar.innerHTML = C.banner.link
        ? '<a style="color:#fff;text-decoration:underline" href="' + esc(C.banner.link) + '">' + esc(pick(C.banner.text)) + '</a>'
        : esc(pick(C.banner.text));
      document.body.insertBefore(bar, document.body.firstChild);
    }
    // 4) logo, favicon, and picture slots (Back Office Logo & Pictures)
    var base = location.pathname.indexOf('/guides/') >= 0 ? '../' : '';
    var resolve = function (u) { return /^(https?:|\/|data:)/.test(u) ? u : base + u; };
    if (C.media && C.media.logo) document.querySelectorAll('.wordmark img, .site-footer img').forEach(function (img) {
      img.src = resolve(C.media.logo);
      if (C.media.logoAlt) img.alt = pick(C.media.logoAlt);
    });
    if (C.media && C.media.favicon) document.querySelectorAll('link[rel="icon"]').forEach(function (l) {
      l.href = resolve(C.media.favicon);
      l.removeAttribute('type');
    });
    // Physician profile photo (homepage card photo comes from doctors rebuild)
    if (C.doctors && C.doctors[0] && C.doctors[0].photo)
      document.querySelectorAll('.phys-photo').forEach(function (img) {
        img.src = resolve(C.doctors[0].photo);
        if (C.doctors[0].photoAlt) img.alt = pick(C.doctors[0].photoAlt);
      });
    // Section pictures: swap by original file name, wherever the page uses it
    var SLOT_FILES = {
      'medcity-campus': 'campus-dawn.jpg', 'medcity-atrium': 'atrium.jpg',
      'medcity-garden': 'garden.jpg', 'medcity-infirmary': 'infirmary.jpg',
      'medcity-skyline': 'boston-skyline.jpg'
    };
    if (C.media && C.media.slots) Object.keys(SLOT_FILES).forEach(function (id) {
      var s = C.media.slots[id];
      if (!s || (!s.url && !s.alt)) return;
      document.querySelectorAll('img[src$="/' + SLOT_FILES[id] + '"], img[data-cms-slot="' + id + '"]')
        .forEach(function (img) {
          if (s.url) { img.src = resolve(s.url); img.setAttribute('data-cms-slot', id); }
          if (s.alt && (s.alt.en || s.alt.es)) {
            img.alt = pick(s.alt);
            img.setAttribute('aria-label', pick(s.alt));
            img.setAttribute('data-en-aria', s.alt.en || '');
            img.setAttribute('data-es-aria', s.alt.es || '');
          }
        });
    });
    // 5) nav + footer rebuild (labels/links from CMS)
    if (C.nav) {
      var ul = document.querySelector('.main-nav ul');
      if (ul) ul.innerHTML = C.nav.map(function (n) {
        if (n.children && n.children.length) return '<li class="has-drop"><button class="nav-parent" data-en="' + esc(n.label.en) + '" data-es="' + esc(n.label.es) + '" aria-haspopup="true" aria-expanded="false">' + esc(pick(n.label)) + '</button><div class="drop">' +
          n.children.map(function (k) { return '<a href="' + esc(k.href) + '" data-en="' + esc(k.label.en) + '" data-es="' + esc(k.label.es) + '">' + esc(pick(k.label)) + '</a>'; }).join('') + '</div></li>';
        return '<li><a href="' + esc(n.href) + '" data-en="' + esc(n.label.en) + '" data-es="' + esc(n.label.es) + '">' + esc(pick(n.label)) + '</a></li>';
      }).join('');
    }
    if (C.footer && C.footer.columns) {
      var cols = document.querySelectorAll('.footer-grid > div');
      C.footer.columns.forEach(function (col, i) {
        var el = cols[i + 1]; if (!el) return;
        el.innerHTML = '<h4 data-en="' + esc(col.title.en) + '" data-es="' + esc(col.title.es) + '">' + esc(pick(col.title)) + '</h4><ul>' +
          col.links.map(function (l) { return '<li><a href="' + esc(l.href) + '" data-en="' + esc(l.label.en) + '" data-es="' + esc(l.label.es) + '">' + esc(pick(l.label)) + '</a></li>'; }).join('') + '</ul>';
      });
    }
    // 5b) Back Office staff login button (header + footer), Theme-Editor controllable.
    // Default ON with default label so already-published content (no backOffice
    // field yet) still shows it; publish cycle cannot erase it.
    document.querySelectorAll('.bpc-backoffice-btn').forEach(function (b) { b.remove(); });
    var bo = C.backOffice || {};
    var boLabel = (bo.label && (bo.label.en || bo.label.es)) ? bo.label : { en: 'Back Office', es: 'Oficina' };
    var footerOffice = document.querySelector('.footer-bottom a[href="/admin/"], .footer-bottom a[href="/admin/login.html"]');
    if (bo.enabled === false) {
      if (footerOffice) footerOffice.style.display = 'none';
    } else {
      if (footerOffice) {
        footerOffice.style.display = '';
        footerOffice.setAttribute('href', '/admin/login.html');
        footerOffice.setAttribute('data-en', boLabel.en || 'Back Office');
        footerOffice.setAttribute('data-es', boLabel.es || 'Oficina');
        footerOffice.textContent = pick(boLabel);
      }
      var mkBtn = function (dark) {
        var a = document.createElement('a');
        a.className = 'bpc-backoffice-btn';
        a.href = '/admin/login.html';
        a.setAttribute('data-en', boLabel.en || 'Back Office');
        a.setAttribute('data-es', boLabel.es || 'Oficina');
        a.setAttribute('aria-label', (boLabel.en || 'Back Office') + ' — staff login');
        a.textContent = pick(boLabel);
        a.style.cssText = 'display:inline-block;margin-left:10px;padding:3px 12px;border:1px solid ' +
          (dark ? 'rgba(255,255,255,.45);color:#fff' : 'rgba(27,44,66,.35);color:inherit') +
          ';border-radius:999px;font-size:.82em;font-weight:600;text-decoration:none;white-space:nowrap';
        return a;
      };
      var headerTop = document.querySelector('.header-top .wrap > span:last-child');
      if (headerTop) headerTop.appendChild(mkBtn(true));
      var footerBottom = document.querySelector('.footer-bottom');
      if (footerBottom && !footerOffice) footerBottom.appendChild(mkBtn(true));
      else if (footerOffice) footerOffice.style.cssText =
        'display:inline-block;padding:3px 12px;border:1px solid rgba(255,255,255,.45);' +
        'border-radius:999px;font-weight:600;text-decoration:none;white-space:nowrap';
    }
    // 6) homepage structured blocks
    if (slug === 'index') {
      var hero = document.querySelector('.hero');
      if (hero && C.hero) {
        var set = function (sel, val) { var e = hero.querySelector(sel); if (e && val) { e.setAttribute('data-en', val.en || ''); e.setAttribute('data-es', val.es || ''); e.textContent = pick(val); } };
        set('.eyebrow', C.hero.eyebrow); set('h1', C.hero.h1); set('.lead', C.hero.lead);
      }
      var svc = document.querySelector('[data-cms-section="centers"] .grid');
      if (svc && C.services) svc.innerHTML = C.services.map(function (s) {
        return '<div class="card"><div class="icon-badge">' + esc(s.icon || '') + '</div><h3 data-en="' + esc(s.title.en) + '" data-es="' + esc(s.title.es) + '">' + esc(pick(s.title)) + '</h3><p data-en="' + esc(s.desc.en) + '" data-es="' + esc(s.desc.es) + '">' + esc(pick(s.desc)) + '</p><a class="card-link" href="' + esc(s.href) + '">' + (lang() === 'es' ? 'Más información →' : 'Learn more →') + '</a></div>';
      }).join('');
      var cond = document.querySelector('[data-cms-section="conditions"] .hero-badges');
      if (cond && C.conditions) cond.innerHTML = C.conditions.map(function (c) {
        return '<span data-en="' + esc(c.en) + '" data-es="' + esc(c.es) + '">' + esc(pick(c)) + '</span>';
      }).join('');
      var docs = document.querySelector('[data-cms-section="physicians"] .grid');
      if (docs && C.doctors) docs.innerHTML = C.doctors.map(function (d) {
        var photo = d.photo ? '<img class="doc-photo" src="' + esc(d.photo) + '" alt="' + esc(d.photoAlt ? pick(d.photoAlt) : pick(d.name)) + '">'
          : '<div class="monogram">' + esc((pick(d.name).replace('Dr. ', '')[0] || '') + (pick(d.name).split(' ').pop()[0] || '')) + '</div>';
        return '<div class="card doc-card">' + photo + '<h3 data-en="' + esc(d.name.en) + '" data-es="' + esc(d.name.es) + '">' + esc(pick(d.name)) + '</h3><p class="doc-role" data-en="' + esc(d.role.en) + '" data-es="' + esc(d.role.es) + '">' + esc(pick(d.role)) + '</p><span class="verify-note" data-en="' + esc(d.note.en) + '" data-es="' + esc(d.note.es) + '">' + esc(pick(d.note)) + '</span><div><a class="btn btn-teal btn-sm" style="margin-top:1rem" href="' + esc(d.href) + '">' + (lang() === 'es' ? 'Ver perfil' : 'View Profile') + '</a></div></div>';
      }).join('');
    }
    // 7) chatbot on/off + greeting
    var bot = document.getElementById('bpc-bot');
    if (bot && C.chatbot) bot.style.display = C.chatbot.enabled === false ? 'none' : '';
    if (C.chatbot && window.BPC_BOT_DATA) {
      var g = (window.BPC_BOT_DATA.faq || []).find(function (e) { return e.id === 'greeting'; });
      if (g && C.chatbot.greeting) g.a = { en: C.chatbot.greeting.en, es: C.chatbot.greeting.es };
      if (C.chatbot.title) { window.BPC_BOT_DATA.ui.en.title = C.chatbot.title.en; window.BPC_BOT_DATA.ui.es.title = C.chatbot.title.es; }
    }
    // 8) booking demo notice stays labeled (BAA gate) — text from CMS
    if (C.booking && C.booking.notice) document.querySelectorAll('.notice-demo p').forEach(function (p) {
      p.setAttribute('data-en', C.booking.notice.en || ''); p.setAttribute('data-es', C.booking.notice.es || '');
      p.textContent = pick(C.booking.notice);
    });
    document.dispatchEvent(new CustomEvent('bpc-cms-applied'));
  }

  if (preview) {
    document.addEventListener('click', function (e) {
      var sec = e.target.closest('[data-cms-section]');
      if (sec) { e.preventDefault(); parent.postMessage({ type: 'bpc-cms-click', section: sec.getAttribute('data-cms-section') }, '*'); }
    }, true);
    window.addEventListener('message', function (e) {
      if (e.data && e.data.type === 'bpc-cms-preview') applyContent(e.data.content);
    });
    tagSections();
    parent.postMessage({ type: 'bpc-cms-ready', slug: slug }, '*');
  } else {
    fetch('/api/bpc-content').then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) { if (d && d.ok) applyContent(d.content); })
      .catch(function () { /* static fallback stays */ });
  }
  document.addEventListener('bpc-lang', function () {
    if (window.__BPC_CMS__) applyContent(window.__BPC_CMS__);
  });
  window.BPC_CMS_APPLY = applyContent;
})();
