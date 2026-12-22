#!/usr/bin/env python3
"""Boston Pain Center static site generator. Run: python3 build.py"""
import html, os

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGE_LANG = 'es'

def esc(s): return html.escape(str(s), quote=True)

def t(en, es, tag='p', cls='', extra=''):
    """Bilingual leaf element. Default text follows the page's default language."""
    default = es if PAGE_LANG == 'es' else en
    c = f' class="{cls}"' if cls else ''
    x = f' {extra}' if extra else ''
    return f'<{tag}{c} data-en="{esc(en)}" data-es="{esc(es)}"{x}>{esc(default)}</{tag}>'

def tph(en, es):
    return f'data-en-ph="{esc(en)}" data-es-ph="{esc(es)}" placeholder="{esc(es if PAGE_LANG=="es" else en)}"'

PHONE_DISPLAY = "(617) 361-2166"  # real clinic number (set 2026-11-01)

# Social media presence. Fill in a profile URL to show its icon in the footer
# (empty string = hidden). Create the accounts first, then paste the links here.
SOCIAL = {
    'youtube': 'https://www.youtube.com/@hydeparkpainmanagement1651',
    'instagram': '',  # personal account pulled per DrMorgan 2026-10-02 — link only a BPC business account
    'facebook': 'https://www.facebook.com/Bostonpaincenter',
}

NAV = [
    ('home', 'index.html', 'Home', 'Inicio', None),
    ('about', 'about.html', 'About', 'Nosotros', None),
    ('medcity', 'medical-city.html', 'Medical City of Boston', 'Medical City of Boston', None),
    ('memorial', 'adriana.html', 'In Memory', 'En memoria', None),
    ('physicians', None, 'Physicians', 'Médicos', [
        ('roberto', 'dr-roberto-feliz.html', 'Dr. Roberto Feliz', 'Dr. Roberto Feliz'),
        ('eddie', 'dr-eddie-feliz.html', 'Dr. Eddie Feliz', 'Dr. Eddie Feliz'),
    ]),
    ('pain', 'pain-management.html', 'Pain Management', 'Manejo del dolor', None),
    ('regen', None, 'Regenerative', 'Medicina regenerativa', [
        ('regen-overview', 'regenerative-medicine.html', 'Overview', 'Vista general'),
        ('prp', 'prp-therapy.html', 'PRP Therapy', 'Terapia PRP'),
        ('stem', 'stem-cell-therapy.html', 'Stem Cell Therapy', 'Terapia con células madre'),
        ('exosome', 'exosome-therapy.html', 'Exosome Therapy', 'Terapia con exosomas'),
        ('peptide', 'peptide-therapy.html', 'Peptide Therapy', 'Terapia con péptidos'),
    ]),
    ('crps', 'crps-center.html', 'CRPS Center', 'Centro de CRPS', None),
    ('ketamine', 'ketamine-infusion.html', 'Ketamine', 'Ketamina', None),
    ('telehealth', 'telehealth.html', 'Telehealth', 'Telesalud', None),
    ('second', 'second-opinions.html', 'Second Opinions', 'Segundas opiniones', None),
    ('media', None, 'Media', 'Medios', [
        ('podcast', 'podcast.html', 'Podcast', 'Podcast'),
        ('tips', 'video-tips.html', 'Daily Video Tips', 'Consejos diarios en video'),
    ]),
    ('resources', 'patient-resources.html', 'Resources', 'Recursos', None),
    ('pro', 'professional-portal.html', 'Professionals', 'Profesionales', None),
    ('contact', 'contact.html', 'Contact', 'Contacto', None),
]

def nav_html(active):
    out = []
    for key, href, en, es, drop in NAV:
        label = es if PAGE_LANG == 'es' else en
        if drop:
            kids = ''.join(
                f'<a href="{h}" class="{"active" if k == active else ""}" data-en="{esc(ke)}" data-es="{esc(ks)}">{esc(ks if PAGE_LANG=="es" else ke)}</a>'
                for k, h, ke, ks in drop)
            is_active = ' active' if any(k == active for k, _, _, _ in drop) else ''
            out.append(
                f'<li class="has-drop"><button class="nav-parent{is_active}" data-en="{esc(en)}" data-es="{esc(es)}" aria-haspopup="true" aria-expanded="false">{esc(label)}</button>'
                f'<div class="drop">{kids}</div></li>')
        else:
            cls = 'active' if key == active else ''
            out.append(f'<li><a href="{href}" class="{cls}" data-en="{esc(en)}" data-es="{esc(es)}">{esc(label)}</a></li>')
    return '\n'.join(out)

def header_html(active):
    sched_en, sched_es = 'Schedule', 'Agendar'
    sched = sched_es if PAGE_LANG == 'es' else sched_en
    portal_en, portal_es = 'Patient Portal', 'Portal del paciente'
    portal = portal_es if PAGE_LANG == 'es' else portal_en
    return f'''<a class="skip-link" href="#main" data-en="Skip to content" data-es="Ir al contenido">Ir al contenido</a>
<header class="site-header">
  <div class="header-top"><div class="wrap">
    <span><span data-en="Questions? Call " data-es="¿Preguntas? Llame al ">¿Preguntas? Llame al </span><a href="tel:+16173612166">{PHONE_DISPLAY}</a></span>
    <span><a href="patient-portal.html" data-en="Patient Portal (Demo)" data-es="Portal del paciente (Demostración)">Portal del paciente (Demostración)</a> &nbsp;·&nbsp; <span data-en="Se habla español" data-es="Se habla español">Se habla español</span></span>
  </div></div>
  <div class="header-main"><div class="wrap" style="flex-direction:column;align-items:stretch;gap:6px">
    <div style="display:flex;align-items:center;gap:18px;flex-wrap:wrap">
    <a class="wordmark" href="index.html" aria-label="Boston Pain Center — Home"><span style="display:inline-flex;line-height:0"><img src="assets/images/boston-pain-center-logo-reversed.png" alt="Boston Pain Center Inc." style="height:clamp(40px,6vw,64px);width:auto;max-width:52vw;display:block"></span></a>
    <div class="header-actions" style="gap:14px;margin-left:auto">
      <div class="lang-toggle" role="group" aria-label="Language / Idioma">
        <button data-lang="en" aria-label="English">EN</button><button data-lang="es" aria-label="Español">ES</button>
      </div>
      <a class="btn btn-gold btn-sm" style="padding:11px 20px;font-size:.95rem" href="booking.html" data-en="{sched_en}" data-es="{sched_es}">{sched}</a>
      <button class="menu-btn" aria-label="Menu" data-en-aria="Open menu" data-es-aria="Abrir menú">☰</button>
    </div>
    </div>
    <nav class="main-nav" id="mainNav" aria-label="Main" style="margin-left:0"><ul>{nav_html(active)}</ul></nav>
  </div></div>
</header>'''

def social_html():
    """Footer social icons — only renders for platforms with a URL in SOCIAL."""
    icons = {
        'youtube': ('YouTube',
            '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><rect x="1.5" y="5" width="21" height="14" rx="4" fill="#FF0000"/><path d="M10 9.25v5.5L14.75 12Z" fill="#fff"/></svg>'),
        'instagram': ('Instagram',
            '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="none" stroke="#E1306C" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1.3" fill="#E1306C" stroke="none"/></svg>'),
        'facebook': ('Facebook',
            '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="12" cy="12" r="10.5" fill="#1877F2"/><text x="12" y="16.8" text-anchor="middle" font-size="13" font-weight="bold" fill="#fff" font-family="Arial,sans-serif">f</text></svg>'),
    }
    links = []
    for key, (label, svg) in icons.items():
        url = SOCIAL.get(key, '')
        if url:
            links.append(f'<a href="{esc(url)}" target="_blank" rel="noopener" aria-label="{label}" class="soc-link">{svg}</a>')
    if not links:
        return ''
    follow = 'Síguenos' if PAGE_LANG == 'es' else 'Follow us'
    return (f'<div class="social-row"><span data-en="Follow us" data-es="Síguenos">{follow}</span>'
            + ''.join(links) + '</div>')

def footer_html():
    return f'''<div class="emergency-strip" role="alert"><span data-en="Medical emergency? Call " data-es="¿Emergencia médica? Llame al ">¿Emergencia médica? Llame al </span><a href="tel:911">911</a><span data-en=" or go to your nearest emergency department." data-es=" o acuda a la sala de emergencias más cercana."> o acuda a la sala de emergencias más cercana.</span></div>
<footer class="site-footer"><div class="wrap">
  <div class="footer-grid">
    <div>
      <span style="display:inline-block;line-height:0"><img src="assets/images/boston-pain-center-logo-reversed.png" alt="Boston Pain Center Inc." style="height:52px;width:auto;max-width:100%;display:block"></span>
      <p style="font-size:.92rem;margin-top:.9rem" data-en="Pain management and regenerative medicine at our clinic in Hyde Park, Boston." data-es="Manejo integral del dolor y medicina regenerativa en Boston, Massachusetts.">Manejo integral del dolor y medicina regenerativa en Boston, Massachusetts.</p>
      <p style="font-size:.92rem"><a href="tel:+16173612166">{PHONE_DISPLAY}</a><br>
      <span data-en="188 Providence St, Hyde Park, MA 02136" data-es="188 Providence St, Hyde Park, MA 02136">188 Providence St, Hyde Park, MA 02136</span></p>
    </div>
    <div><h4 data-en="Centers" data-es="Centros">Centros</h4><ul>
      <li><a href="pain-management.html" data-en="Pain Management" data-es="Manejo del dolor">Manejo del dolor</a></li>
      <li><a href="regenerative-medicine.html" data-en="Regenerative Medicine" data-es="Medicina regenerativa">Medicina regenerativa</a></li>
      <li><a href="crps-center.html" data-en="CRPS Center" data-es="Centro de CRPS">Centro de CRPS</a></li>
      <li><a href="ketamine-infusion.html" data-en="Ketamine Infusion Center" data-es="Centro de infusión de ketamina">Centro de infusión de ketamina</a></li>
    </ul></div>
    <div><h4 data-en="Patients" data-es="Pacientes">Pacientes</h4><ul>
      <li><a href="booking.html" data-en="Request a Consultation" data-es="Solicitar una consulta">Solicitar una consulta</a></li>
      <li><a href="telehealth.html" data-en="Telehealth" data-es="Telesalud">Telesalud</a></li>
      <li><a href="second-opinions.html" data-en="Second Opinions" data-es="Segundas opiniones">Segundas opiniones</a></li>
      <li><a href="patient-resources.html" data-en="Patient Resources" data-es="Recursos para pacientes">Recursos para pacientes</a></li>
      <li><a href="podcast.html" data-en="Podcast" data-es="Podcast">Podcast</a></li>
      <li><a href="video-tips.html" data-en="Daily Video Tips" data-es="Consejos diarios en video">Consejos diarios en video</a></li>
    </ul></div>
    <div><h4 data-en="Practice" data-es="La clínica">La clínica</h4><ul>
      <li><a href="about.html" data-en="About" data-es="Nosotros">Nosotros</a></li>
      <li><a href="dr-roberto-feliz.html" data-en="Dr. Roberto Feliz" data-es="Dr. Roberto Feliz">Dr. Roberto Feliz</a></li>
      <li><a href="dr-eddie-feliz.html" data-en="Dr. Eddie Feliz" data-es="Dr. Eddie Feliz">Dr. Eddie Feliz</a></li>
      <li><a href="professional-portal.html" data-en="Professional Portal" data-es="Portal profesional">Portal profesional</a></li>
      <li><a href="contact.html" data-en="Contact" data-es="Contacto">Contacto</a></li>
      <li><a href="privacy-disclaimer.html" data-en="Privacy &amp; Medical Disclaimer" data-es="Privacidad y descargo de responsabilidad médica">Privacidad y descargo de responsabilidad médica</a></li>
    </ul></div>
  </div>
{social_html()}
  <div class="footer-bottom">
    <span>© <span data-year></span> <span data-en="Boston Pain Center. All rights reserved." data-es="Boston Pain Center. Todos los derechos reservados.">Boston Pain Center. Todos los derechos reservados.</span></span>
    <span><a href="privacy-disclaimer.html" data-en="Privacy &amp; Disclaimer" data-es="Privacidad y aviso legal">Privacidad y aviso legal</a> · <a href="/admin/login.html" data-en="Back Office" data-es="Oficina">Oficina</a> · <span data-en="For education only. This is not medical advice." data-es="Contenido solo educativo: no sustituye el consejo médico.">Contenido solo educativo: no sustituye el consejo médico.</span></span>
  </div>
</div></footer>'''

def page(title_en, title_es, active, body, default_lang='es', desc_en='', desc_es='', brand=True):
    global PAGE_LANG
    PAGE_LANG = default_lang
    title = title_es if default_lang == 'es' else title_en
    desc = desc_es if default_lang == 'es' else desc_en
    # Logo brand layer: every page loads brand.css after style.css.
    # Per DrMorgan's 2026-10-26 order, the memorial (adriana.html) now
    # carries the same branding as the rest of the site.
    brand_link = '<link rel="stylesheet" href="assets/css/brand.css">\n' if brand else ''
    return f'''<!DOCTYPE html>
<html lang="{default_lang}" data-default-lang="{default_lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title data-en="{esc(title_en)}" data-es="{esc(title_es)}">{esc(title)}</title>
<meta name="description" data-en="{esc(desc_en)}" data-es="{esc(desc_es)}" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Boston Pain Center">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/css/style.css">
{brand_link}<link rel="stylesheet" href="assets/css/bpc-bot.css">
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg">
</head>
<body>
{header_html(active)}
<main id="main">{body}</main>
{footer_html()}
<div id="bpc-bot" class="no-print">
  <div id="bpc-bot-panel" hidden>
    <div id="bpc-bot-head"><span id="bpc-bot-title"></span><button id="bpc-bot-close" type="button" aria-label="Close chat">×</button></div>
    <div id="bpc-bot-msgs" aria-live="polite"></div>
    <div id="bpc-bot-chips"></div>
    <form id="bpc-bot-form"><input id="bpc-bot-input" type="text" autocomplete="off"><button id="bpc-bot-send" type="submit">Send</button></form>
    <div id="bpc-bot-disc"></div>
  </div>
  <button id="bpc-bot-btn" type="button" aria-label="Chat with the visitor assistant"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M20 2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h12l4 4V4c0-1.1-.9-2-2-2Z"/><circle cx="8" cy="11" r="1.4" fill="#0B87AF"/><circle cx="12" cy="11" r="1.4" fill="#0B87AF"/><circle cx="16" cy="11" r="1.4" fill="#0B87AF"/></svg></button>
</div>
<script src="assets/js/main.js"></script>
<script src="assets/js/bpc-bot-data.js"></script>
<script src="assets/js/bpc-bot.js"></script>
<script src="assets/js/cms.js"></script>
</body>
</html>'''

def page_hero(eyebrow_en, eyebrow_es, h1_en, h1_es, lead_en, lead_es, crumb_en='Home', crumb_es='Inicio', tagline_en=None, tagline_es=None):
    tagline = ''
    if tagline_en:
        tagline = '\n  ' + t(tagline_en, tagline_es, 'p', '', 'style="font-family:var(--font-display);font-weight:700;font-size:1.08rem;letter-spacing:.05em;color:var(--gold-bright);margin:.65rem 0 0"')
    return f'''<div class="page-hero"><div class="wrap">
  <div class="breadcrumb"><a href="index.html" data-en="Home" data-es="Inicio">{crumb_es if PAGE_LANG=='es' else crumb_en}</a> / {esc(h1_es if PAGE_LANG=='es' else h1_en)}</div>
  {t(eyebrow_en, eyebrow_es, 'span', 'eyebrow')}
  {t(h1_en, h1_es, 'h1')}{tagline}
  {t(lead_en, lead_es, 'p', 'lead')}
</div></div>'''

def cta_band(h_en, h_es, p_en, p_es):
    return f'''<section><div class="wrap"><div class="cta-band">
  {t(h_en, h_es, 'h2')}
  {t(p_en, p_es, 'p')}
  <div class="hero-ctas">
    <a class="btn btn-gold" href="booking.html" data-en="Request a Consultation" data-es="Solicitar una consulta">{'Solicitar una consulta' if PAGE_LANG=='es' else 'Request a Consultation'}</a>
    <a class="btn btn-ghost-light" href="contact.html" data-en="Contact Us" data-es="Contáctenos">{'Contáctenos' if PAGE_LANG=='es' else 'Contact Us'}</a>
  </div>
</div></div></section>'''

def reg_notice(kind):
    texts = {
      'stem': ('Many stem cell uses are still investigational, and the FDA regulates them. At Boston Pain Center, we consider stem cell–related care only where the law allows it, and only after a physician has assessed you in person. This page is educational. It promises no outcome.',
               'Muchas aplicaciones de células madre siguen siendo de investigación y están sujetas a la regulación de la FDA. Boston Pain Center ofrece evaluación y cuidado relacionados con células madre solo cuando es apropiado según la ley aplicable, y solo después de una evaluación médica individualizada. Esta página es educativa y no promete ningún resultado.'),
      'exosome': ('Exosome treatments are new, and still investigational. The evidence is evolving; so are the rules. Any exosome-related care here starts with a careful physician evaluation and follows the regulations that apply. This page is educational, and it promises no outcome.',
               'Las intervenciones basadas en exosomas son un área emergente y de investigación. La evidencia está en evolución y los marcos regulatorios continúan desarrollándose. Cualquier cuidado relacionado con exosomas en Boston Pain Center sigue una cuidadosa evaluación médica y las regulaciones aplicables. Esta página es educativa y no promete ningún resultado.'),
      'peptide': ('Peptide therapy is never the same for two people, and some uses are off-label. One of our physicians will review whether it could be right for you, including the risks, the alternatives, and the rules. This page is educational. It promises no outcome.',
               'Las terapias con péptidos son individualizadas y algunos usos se consideran fuera de indicación (off-label). Un médico de Boston Pain Center revisará si un plan relacionado con péptidos es apropiado para usted, incluyendo riesgos, alternativas y regulaciones aplicables. Esta página es educativa y no promete ningún resultado.'),
      'ketamine': ('Ketamine infusion for pain and mood disorders is an off-label use, given in a monitored clinical setting. First comes medical screening. Treatment then follows established safety protocols, with a physician supervising. This page is educational and promises no outcome.',
               'La infusión de ketamina para condiciones de dolor y del estado de ánimo es un uso fuera de indicación (off-label) administrado en un entorno clínico monitoreado. La candidatura requiere evaluación médica y el tratamiento sigue protocolos de seguridad establecidos bajo supervisión médica. Esta página es educativa y no promete ningún resultado.'),
    }
    en, es = texts[kind]
    return f'''<div class="notice notice-regulatory"><h4 data-en="Regulatory notice" data-es="Aviso regulatorio">Aviso regulatorio</h4>
    <p data-en="{esc(en)}" data-es="{esc(es)}">{esc(es if PAGE_LANG=='es' else en)}</p></div>'''

def faq(items):
    out = []
    for q_en, q_es, a_en, a_es in items:
        out.append(f'''<div class="faq"><button class="faq-q" data-en="{esc(q_en)}" data-es="{esc(q_es)}">{esc(q_es if PAGE_LANG=='es' else q_en)}</button>
        <div class="faq-a" data-en="{esc(a_en)}" data-es="{esc(a_es)}">{esc(a_es if PAGE_LANG=='es' else a_en)}</div></div>''')
    return '\n'.join(out)

def verify_badge():
    return t('',
             'Datos del médico pendientes de verificación — se publican solo después de la revisión.',
             'span', 'verify-note')

def write(name, content):
    path = os.path.join(ROOT, name)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('wrote', name, len(content), 'bytes')

# ============================ HOME ============================
def build_index():
    centers = [
        ('pain-management.html', '🎯', 'Pain Management', 'Manejo del dolor',
         'We start by finding out where the pain is coming from. If a procedure makes sense, imaging helps us place it accurately, and we keep your other doctors in the loop.',
         'Evaluación integral, procedimientos intervencionistas guiados por imagen y planes de tratamiento coordinados.'),
        ('regenerative-medicine.html', '🌱', 'Regenerative Medicine', 'Medicina regenerativa',
         'Plain answers about PRP, stem cells, exosomes, and peptides, including what the rules allow and what is still unproven.',
         'Educación sobre PRP, células madre, exosomas y péptidos — con orientación regulatoria clara y honesta.'),
        ('crps-center.html', '🧠', 'CRPS Center', 'Centro de CRPS',
         'CRPS needs time and a careful exam. That is what this clinic within the clinic is for.',
         'Evaluación y manejo especializados para el síndrome de dolor regional complejo.'),
        ('ketamine-infusion.html', '💧', 'Ketamine Infusion Center', 'Centro de infusión de ketamina',
         'Infusions for certain pain and mood conditions, after screening, with monitoring the whole time you are here.',
         'Infusiones con evaluación previa y monitoreo, para ciertas afecciones de dolor y del estado de ánimo.'),
    ]
    center_cards = '\n'.join(
        f'''<div class="card"><div class="icon-badge">{icon}</div><h3 data-en="{esc(en)}" data-es="{esc(es)}">{esc(es if PAGE_LANG=='es' else en)}</h3>
        <p data-en="{esc(den)}" data-es="{esc(des)}">{esc(des if PAGE_LANG=='es' else den)}</p>
        <a class="card-link" href="{href}" data-en="Learn more →" data-es="Más información →">{'Más información →' if PAGE_LANG=='es' else 'Learn more →'}</a></div>'''
        for href, icon, en, es, den, des in centers)
    conditions = ['CRPS', 'Neuropathic pain', 'Spine disorders', 'Joint pain', 'Fibromyalgia', 'Migraine', 'Tendon injuries', 'Peripheral nerve pain']
    conditions_es = ['CRPS', 'Dolor neuropático', 'Trastornos de la columna', 'Dolor articular', 'Fibromialgia', 'Migraña', 'Lesiones de tendones', 'Dolor en los nervios periféricos']
    cond_chips = '\n'.join(
        f'<span data-en="{esc(en)}" data-es="{esc(es)}">{esc(es if PAGE_LANG=="es" else en)}</span>' for en, es in zip(conditions, conditions_es))
    why = [
        ('Care based on evidence', 'Atención basada en la evidencia', 'We use treatments the current evidence supports, and we will tell you when it does not.', 'Evaluación y tratamiento basados en la evidencia clínica actual.'),
        ('Image-guided procedures', 'Procedimientos guiados por imagen', 'When a needle needs to go somewhere exact, we use imaging to guide it.', 'Técnicas de precisión, con apoyo de imágenes cuando corresponde.'),
        ('A plan that fits you', 'Planes individualizados', 'Your history matters here, and so does what you want to get back to doing. If something is not working, the plan changes.', 'Planes de tratamiento adaptados a su historial, sus metas y su respuesta al tratamiento.'),
        ('Monitored infusions', 'Infusiones monitoreadas', 'Some therapies need watching. Our infusion area is set up for that.', 'Un espacio de infusión con monitoreo constante, para ciertas terapias.'),
        ('We talk to your other doctors', 'Atención coordinada', 'With your permission, we share notes with the physicians and therapists already treating you, so nobody is working blind.', 'Comunicación con sus médicos actuales y con su equipo de atención.'),
        ('Visits that are not rushed', 'Experiencia centrada en el paciente', 'We explain things in plain English or Spanish, and we leave time for your questions.', 'Explicaciones claras, visitas sin prisa y atención bilingüe.'),
    ]
    why_cards = '\n'.join(
        f'''<div class="card"><h3 data-en="{esc(en)}" data-es="{esc(es)}">{esc(es if PAGE_LANG=='es' else en)}</h3>
        <p data-en="{esc(den)}" data-es="{esc(des)}">{esc(des if PAGE_LANG=='es' else den)}</p></div>'''
        for en, es, den, des in why)
    body = f'''
<section class="hero"><div class="wrap">
  {t('Boston Pain Center — Boston, Massachusetts', 'Boston Pain Center — Boston, Massachusetts', 'span', 'eyebrow')}
  {t('Pain care in Hyde Park, Boston', 'Regenerar. Restaurar. Aliviar.', 'h1')}
  <div class="gold-rule"></div>
  {t('If pain is running your days, come in and talk with a physician about what can actually be done. We offer interventional procedures and regenerative options, and we will be straight with you about both.',
     'Manejo integral del dolor, medicina regenerativa y procedimientos intervencionistas, todo centrado en usted y en sus objetivos.', 'p', 'lead')}
  <div class="hero-ctas">
    <a class="btn btn-gold" href="booking.html" data-en="Request a Consultation" data-es="Solicitar una consulta">{'Solicitar una consulta' if PAGE_LANG=='es' else 'Request a Consultation'}</a>
    <a class="btn btn-ghost-light" href="telehealth.html" data-en="Telehealth Visit" data-es="Visita por telesalud">{'Visita por telesalud' if PAGE_LANG=='es' else 'Telehealth Visit'}</a>
    <a class="btn btn-ghost-light" href="second-opinions.html" data-en="Second Opinion" data-es="Segunda opinión">{'Segunda opinión' if PAGE_LANG=='es' else 'Second Opinion'}</a>
  </div>
  <div class="hero-badges">
    <span data-en="Se habla español" data-es="Se habla español">Se habla español</span>
    <span data-en="Physician-led care" data-es="Atención dirigida por médicos">Atención dirigida por médicos</span>
    <span data-en="In-person &amp; telehealth" data-es="En persona y por telesalud">En persona y por telesalud</span>
  </div>
</div></section>

<section><div class="wrap">
  {t('What we do here', 'Centros de excelencia', 'span', 'eyebrow')}
  {t('Four areas of care, one clinic', 'Atención especializada bajo un mismo techo', 'h2')}
  <div class="gold-rule"></div>
  <div class="grid grid-4">{center_cards}</div>
</div></section>

<section class="section-alt"><div class="wrap">
  {t('Meet our physicians', 'Conozca a nuestros médicos', 'span', 'eyebrow')}
  {t('You will see a physician', 'Atención dirigida por médicos, con el paciente primero', 'h2')}
  <div class="gold-rule"></div>
  <div class="grid grid-2">
    <div class="card doc-card"><img class="doc-photo" src="assets/images/roberto-feliz-portrait.jpg" alt="Dr. Roberto Feliz — Boston Pain Center">
      {t('Dr. Roberto Feliz', 'Dr. Roberto Feliz', 'h3')}
      {t('Physician — Boston Pain Center', 'Médico — Boston Pain Center', 'p', 'doc-role')}
      {verify_badge()}
      <div><a class="btn btn-teal btn-sm" style="margin-top:1rem" href="dr-roberto-feliz.html" data-en="View Profile" data-es="Ver perfil">{'Ver perfil' if PAGE_LANG=='es' else 'View Profile'}</a></div>
    </div>
    <div class="card doc-card"><div class="monogram">EF</div>
      {t('Dr. Eddie Feliz', 'Dr. Eddie Feliz', 'h3')}
      {t('Physician — Boston Pain Center', 'Médico — Boston Pain Center', 'p', 'doc-role')}
      {verify_badge()}
      <div><a class="btn btn-teal btn-sm" style="margin-top:1rem" href="dr-eddie-feliz.html" data-en="View Profile" data-es="Ver perfil">{'Ver perfil' if PAGE_LANG=='es' else 'View Profile'}</a></div>
    </div>
  </div>
</div></section>

<section><div class="wrap">
  {t('Conditions we evaluate', 'Afecciones que evaluamos', 'span', 'eyebrow')}
  {t('Problems people bring to us', 'En qué podemos ayudarle', 'h2')}
  <div class="gold-rule"></div>
  <div class="hero-badges" style="margin-top:0">{cond_chips}</div>
  {t('Not on this list? It may still belong here. A consultation is how we find out.',
     '¿No sabe si su afección es de las que tratamos? Una consulta es el mejor primer paso.', 'p', 'kbd-hint')}
</div></section>

<section class="section-alt"><div class="wrap">
  {t('Why Boston Pain Center', 'Por qué Boston Pain Center', 'span', 'eyebrow')}
  {t('How we work', 'Un enfoque cuidadoso y coordinado', 'h2')}
  <div class="gold-rule"></div>
  <div class="grid grid-3">{why_cards}</div>
</div></section>

<section><div class="wrap"><div class="two-col">
  <div class="card">
    {t('If you cannot come in', 'Atención desde donde esté', 'span', 'eyebrow')}
    {t('Telehealth & second opinions', 'Telesalud y segundas opiniones', 'h3')}
    {t('A video visit can work for a consultation or a second look at your records. Where you live and where the physician is licensed both matter, so we check that first.',
       'Reúnase con su médico por videollamada segura, u obtenga una revisión independiente de su diagnóstico y de sus opciones, dondequiera que se encuentre, según lo permitan la licencia médica y la ley aplicable.', 'p')}
    <div class="hero-ctas">
      <a class="btn btn-teal" href="telehealth.html" data-en="How Telehealth Works" data-es="Cómo funciona la telesalud">{'Cómo funciona la telesalud' if PAGE_LANG=='es' else 'How Telehealth Works'}</a>
      <a class="btn btn-outline" href="second-opinions.html" data-en="Request a Second Opinion" data-es="Solicitar una segunda opinión">{'Solicitar una segunda opinión' if PAGE_LANG=='es' else 'Request a Second Opinion'}</a>
    </div>
  </div>
  <div class="card">
    {t('Between visits', 'Aprenda cada semana', 'span', 'eyebrow')}
    {t('Dr. Feliz Podcast & daily tips', 'Podcast del Dr. Feliz y consejos diarios', 'h3')}
    {t('Dr. Roberto Feliz records a weekly podcast and short daily video tips. They are meant to be useful, not technical: pain, recovery, and regenerative medicine in ordinary words.',
       'Un podcast semanal y videos breves con consejos diarios del Dr. Roberto Feliz: explicaciones en lenguaje sencillo sobre el dolor, la recuperación y la medicina regenerativa.', 'p')}
    <div class="hero-ctas">
      <a class="btn btn-teal btn-sm" href="podcast.html" data-en="Listen" data-es="Escuchar">{'Escuchar' if PAGE_LANG=='es' else 'Listen'}</a>
      <a class="btn btn-outline btn-sm" href="video-tips.html" data-en="Daily Tips" data-es="Consejos diarios">{'Consejos diarios' if PAGE_LANG=='es' else 'Daily Tips'}</a>
    </div>
  </div>
</div></div></section>
{cta_band('Not sure where to start?', 'Dé el primer paso',
          'Request a consultation or a second opinion — including if you are an international patient without insurance.',
          'Solicite una consulta o una segunda opinión, también si es un paciente internacional sin seguro.')}
'''
    return page('Boston Pain Center | Pain care in Hyde Park, Boston',
                'Boston Pain Center | Regenerar. Restaurar. Aliviar.', 'home', body,
                desc_en='Boston Pain Center in Hyde Park, Boston: physician-led pain management, regenerative medicine, telehealth, and second opinions in English and Spanish.',
                desc_es='Manejo integral del dolor y medicina regenerativa en Boston, MA. Solicite una consulta o segunda opinión en línea.')

# ============================ ABOUT ============================
def build_about():
    body = page_hero('About Boston Pain Center', 'Sobre Boston Pain Center',
        'We treat the person, not only the pain', 'Cuidado centrado en la persona, no solo en el dolor',
        'People come to us because pain has narrowed their lives. Our job is to examine carefully, say honestly what may help, and keep the rest of your care team informed.',
        'Nuestra misión es clara: evaluación cuidadosa, orientación honesta y cuidado coordinado para personas que viven con dolor.')
    body += f'''
<section><div class="wrap"><div class="two-col"><div>
  {t('Our philosophy', 'Nuestra filosofía', 'span', 'eyebrow')}
  {t('Listen first. Then plan.', 'Escuchar primero. Luego planificar.', 'h2')}
  <div class="gold-rule"></div>
  {t('Two people can carry the same diagnosis and live with it very differently. One cannot sleep. The other cannot work. So the first visit is mostly listening: your history, what you have already tried, and what you need your body to do again.',
     'El dolor es personal. Dos personas con el mismo diagnóstico pueden tener experiencias muy diferentes — por eso comenzamos escuchando. Su historial, sus objetivos y su respuesta a tratamientos previos dan forma a todo lo que sigue.', 'p')}
  {t('Then your physician builds a plan with you. Depending on the case, that might mean a procedure, a regenerative option, infusion therapy, rehabilitation, medication, or some combination. Whatever we propose, we explain it in plain language, in English or Spanish, before you decide.',
     'A partir de ahí, su médico elabora un plan que puede combinar procedimientos intervencionistas, opciones regenerativas, terapia de infusión, coordinación de rehabilitación y manejo de medicamentos — siempre explicado en lenguaje claro, en inglés o español.', 'p')}
</div><div>
  <div class="card">{t('Our care model', 'Nuestro modelo de cuidado', 'h3')}
  {t('1. A full evaluation. We take your history, examine you, and read your prior imaging and records.', '1. Evaluación integral — historial, examen y revisión de imágenes y registros previos.', 'p')}
  {t('2. A diagnosis in plain words: what we found, and what it means for your daily life.', '2. Diagnóstico en lenguaje claro — lo que encontramos y lo que significa para usted.', 'p')}
  {t('3. Your options, laid out openly, with benefits, risks, and the alternatives, including doing nothing for now.', '3. Plan individualizado — opciones, beneficios, riesgos y alternativas discutidos abiertamente.', 'p')}
  {t('4. Follow-through. We stay in touch with your other doctors and adjust the plan as you respond.', '4. Seguimiento coordinado — nos mantenemos en comunicación con su equipo de cuidado.', 'p')}
  </div>
</div></div></div></section>
<section class="section-alt"><div class="wrap">
  {t('What guides us', 'Lo que nos guía', 'span', 'eyebrow')}
  {t('Our commitments', 'Nuestros compromisos', 'h2')}<div class="gold-rule"></div>
  <div class="grid grid-3">
    <div class="card">{t('Honest guidance', 'Orientación honesta', 'h3')}{t('If we think a treatment is unlikely to help you, we will say so, and we will talk about what might.', 'Si es poco probable que un tratamiento le ayude, se lo diremos — y le explicaremos qué podría ayudar.', 'p')}</div>
    <div class="card">{t('No outcome promises', 'Sin promesas de resultados', 'h3')}{t('No honest physician can guarantee a result. We would rather set expectations you can plan around.', 'La medicina tiene incertidumbres. Discutimos expectativas realistas, nunca garantías.', 'p')}</div>
    <div class="card">{t('Bilingual care', 'Atención bilingüe', 'h3')}{t('Everything here happens in English or Spanish, from the front desk to the procedure room. You should never leave unsure of what was said.', 'Atención completa en inglés y español — porque entender su plan es importante.', 'p')}</div>
  </div>
</div></section>
{cta_band('Meet the physicians', 'Conozca a los médicos detrás de la misión',
          'Your care here is led by physicians, not handed off.',
          'Atención dirigida por médicos, con perfiles publicados después de la verificación.')}
'''
    return page('About | Boston Pain Center', 'Nosotros | Boston Pain Center', 'about', body,
                desc_en='How Boston Pain Center works: careful evaluation, honest guidance, and care in English and Spanish.',
                desc_es='Misión, filosofía y modelo de cuidado de Boston Pain Center.')

# ============================ MEMORIAL ============================
def build_memorial():
    A = 'assets/images/adriana/'
    GFM = 'https://www.gofundme.com/f/adriana-feliz-legacy-fund-hlh-research-scholarship'

    # ---- profile header: cover + circular portrait + name ----
    body = f'''
<div class="mv2">
  <div class="mv2-coverwrap"><img class="mv2-cover" src="{A}fb-ocean-cover.jpg" alt="Adriana at the ocean, holding her child"></div>
  <div class="wrap mv2-head">
    <img class="mv2-avatar" src="{A}fb-graduation-portrait.jpg" alt="Dr. Adriana Feliz, MD">
    {t('Adriana Feliz (Perea), MD, MBS', 'Adriana Feliz (Perea), MD, MBS', 'h1', 'mv2-name')}
    <div class="mv2-rule"></div>
    {t('March 25, 1991 – October 16, 2026', '25 de marzo de 1991 – 16 de octubre de 2026', 'p', 'mv2-dates')}
    {t('Geisinger Commonwealth School of Medicine · Neurology', 'Geisinger Commonwealth School of Medicine · Neurología', 'p', 'mv2-line')}
    {t('Her family: husband Joey Perea · children Jaelyn and Liam · parents Roberto and Blanca Iris · siblings Alejandra and Tito',
       'Su familia: su esposo Joey Perea · sus hijos Jaelyn y Liam · sus padres Roberto y Blanca Iris · sus hermanos Alejandra y Tito', 'p', 'mv2-family')}
  </div>
'''

    # ---- memorial video (TOP of page, per owner 2026-10-22: "keep top long video") ----
    body += f'''
  <div class="wrap mv2-block">
    <video class="mv2-video" controls preload="metadata" poster="{A}adriana-feliz-portrait.jpg" src="{A}memorial-video.mp4"></video>
  </div>
'''

    # ---- intro card (condensed from the approved campaign story) ----
    body += f'''
  <div class="wrap mv2-block"><div class="mv2-card mv2-intro">
    {t('She cared until her last breath.', 'Ella cuidó hasta su último aliento.', 'p', 'mv2-lede')}
    {t('Dr. Adriana Feliz, MD was a 35-year-old physician and mother who devoted her life to caring for others — and she kept caring until her last breath. Her illness began with a viral infection; after it passed, her immune system did not switch off and began attacking her own organs — a rare condition called HLH. Her father, Dr. Roberto Feliz, stood beside her ICU team and fought for her with everything medicine has — in his words, “Le tiré todo!!!” (“I threw everything at it.”) Despite all of it, Adriana passed away on October 16, 2026 — and no one who loved her left anything undone.',
       'La Dra. Adriana Feliz, MD fue una médica de 35 años y madre que dedicó su vida a cuidar a los demás — y cuidó hasta su último aliento. Su enfermedad comenzó con una infección viral; después de que la infección pasó, su sistema inmunológico no se apagó y comenzó a atacar sus propios órganos — una enfermedad rara llamada HLH (linfohistiocitosis hemofagocítica). Su padre, el Dr. Roberto Feliz, estuvo junto a su equipo de la UCI y luchó por ella con todo lo que la medicina puede ofrecer — en sus palabras: «Le tiré todo!!!». A pesar de todo, Adriana falleció el 16 de octubre de 2026 — y nadie que la amaba dejó algo sin intentar.', 'p')}
  </div></div>
'''

    # ---- the wall: timeline feed of her moments, oldest to newest ----
    moments = [
        ('December 10, 2018', '10 de diciembre de 2018',
         'DREAMS DO COME TRUE!!!! … And on December 10, 2018 my door finally opened!! I am going to be a DOCTOR!!!',
         '¡¡¡LOS SUEÑOS SE HACEN REALIDAD!!! … ¡Y el 10 de diciembre de 2018 mi puerta por fin se abrió! ¡¡Voy a ser MÉDICA!!',
         '', '',
         'https://www.facebook.com/photo?fbid=10211371766164486&set=p.10211371766164486',
         'View on Facebook →', 'Ver en Facebook →'),
        ('May 6, 2019', '6 de mayo de 2019',
         'Exactly one year ago, I earned a Masters of Biomedical Sciences degree at Geisinger Commonwealth… Dreams do come true!!',
         'Hace exactamente un año, obtuve una maestría en Ciencias Biomédicas en Geisinger Commonwealth… ¡¡Los sueños se hacen realidad!!',
         '', A + '06-adriana-honor-certificate.jpg',
         'https://www.facebook.com/adriana.feliz.73/posts/pfbid0AuRtcZcnkMuDaGadSS6NCHK3Bh2q2eLJi6dLW6FEJnX5tZcHosCuX3XXhT5kFFfZl',
         'View on Facebook →', 'Ver en Facebook →'),
        ('August 2, 2019', '2 de agosto de 2019',
         'Today I can say loud and proud that I am going to be a Doctor!!',
         '¡Hoy puedo decir alto y con orgullo que voy a ser médica!',
         '', A + '07-adriana-white-coat-geisinger.jpg',
         'https://www.facebook.com/adriana.feliz.73/posts/pfbid02g3thaSG5YfeZ7jiYv1cTpEbhcTYMxqPbZbxjwRc3Hv2oj2Jv7v1MkhfDtij4iK1nl',
         'View on Facebook →', 'Ver en Facebook →'),
        ('May 4, 2024', '4 de mayo de 2024',
         'So proud to continue your legacy of being a physician! … Dr. Feliz 2.0 has entered the chat',
         '¡Tan orgullosa de continuar tu legado como médica! … La Dra. Feliz 2.0 ha entrado al chat',
         '', A + '08-physician-legacy-roberto.jpg',
         'https://www.facebook.com/adriana.feliz.73/posts/pfbid034VgBB14Xsa8t8wa2BXTrzxN6omCDdM6HvYrBtniM3Lnf9hExdoQPL8eWfsvhUwgTl',
         'View on Facebook →', 'Ver en Facebook →'),
        ('May 5, 2024', '5 de mayo de 2024',
         'Allow me to reintroduce myself — Dr. Adriana Feliz, MD, MBS',
         'Permítanme presentarme de nuevo: Dra. Adriana Feliz, MD, MBS',
         '', A + '09-graduation-diploma-roberto.jpg',
         'https://www.facebook.com/adriana.feliz.73/posts/pfbid0kMSMKX6ATvDuXe9FEsVCNtZeF16ebrnq1pbDaa7HBVAhuSu3d9jr1MTxrnq4uLbol',
         'View on Facebook →', 'Ver en Facebook →'),
        ('January 11, 2026', '11 de enero de 2026',
         'Being a doctor is kinda crazy…',
         'Ser médica es una locura…',
         'Her reflection on switching between breaking devastating news to a patient’s family and being Mom at home — within the same hour.',
         '',
         'https://www.facebook.com/reel/1907322623203547',
         'Watch the reel on Facebook →', 'Ver el reel en Facebook →'),
        ('February 5, 2026', '5 de febrero de 2026',
         "What I've been up to lately on top of neurology residency…. BAKING!! … It's become my happy place!",
         'Lo que he estado haciendo últimamente, además de la residencia de neurología… ¡¡HORNEAR!! … ¡Se ha convertido en mi lugar feliz!',
         '', '',
         'https://www.facebook.com/adriana.feliz.73/posts/pfbid0MVJKvXLsGsqkbHRzLvtvwWifE7zuX4hmAW5ucY7awuJVLDNqnpCabQEpjggjaHK4l',
         'View on Facebook →', 'Ver en Facebook →'),
    ]
    alts = {
        A + '06-adriana-honor-certificate.jpg': 'Adriana holding her Alpha Epsilon Lambda honor certificate',
        A + '07-adriana-white-coat-geisinger.jpg': 'Adriana in her white coat at the Geisinger Commonwealth sign',
        A + '08-physician-legacy-roberto.jpg': 'Adriana with her father at Geisinger Commonwealth, wearing her Physician Legacy sash',
        A + '09-graduation-diploma-roberto.jpg': 'Adriana with her father on graduation day, holding her diploma',
    }
    cards = []
    for d_en, d_es, q_en, q_es, x_en, img, url, l_en, l_es in moments:
        # x_en doubles as the ES description slot when it is a tuple; here plain EN-only note handled below
        photo = ''
        if img:
            photo = f'\n    <img class="mv2-pimg" src="{img}" alt="{esc(alts.get(img, "Adriana Feliz"))}" loading="lazy">'
        note = ''
        cards.append(f'''<article class="mv2-post">
    <div class="mv2-posthead"><img class="mv2-thumb" src="{A}fb-graduation-portrait.jpg" alt="Adriana Feliz">
      <div><span class="mv2-pname">Adriana Feliz</span>{t(d_en, d_es, 'span', 'mv2-pdate')}</div>
    </div>
    {t(q_en, q_es, 'p', 'mv2-ptext')}{note}{photo}
    <a class="mv2-plink" href="{url}" target="_blank" rel="noopener" data-en="{esc(l_en)}" data-es="{esc(l_es)}">{esc(l_es if PAGE_LANG=='es' else l_en)}</a>
  </article>''')
    # reel card (index 5) gets its reflection note, in both languages
    reel_note = f'''<article class="mv2-post">
    <div class="mv2-posthead"><img class="mv2-thumb" src="{A}fb-graduation-portrait.jpg" alt="Adriana Feliz">
      <div><span class="mv2-pname">Adriana Feliz</span>{t('January 11, 2026', '11 de enero de 2026', 'span', 'mv2-pdate')}</div>
    </div>
    {t('Being a doctor is kinda crazy…', 'Ser médica es una locura…', 'p', 'mv2-ptext')}
    {t('Her reflection on switching between breaking devastating news to a patient’s family and being Mom at home — within the same hour.',
       'Su reflexión sobre pasar de dar una noticia devastadora a la familia de un paciente a ser mamá en casa — en la misma hora.', 'p', 'mv2-pnote')}
    <a class="mv2-plink" href="https://www.facebook.com/reel/1907322623203547" target="_blank" rel="noopener" data-en="Watch the reel on Facebook →" data-es="Ver el reel en Facebook →">{'Ver el reel en Facebook →' if PAGE_LANG=='es' else 'Watch the reel on Facebook →'}</a>
  </article>'''
    cards[5] = reel_note
    feed = '\n  '.join(cards)
    body += f'''
  <div class="wrap mv2-block">
    {t('Her wall', 'Su muro', 'h2', 'mv2-h')}
    {t('Moments from her own timeline, in her own words.', 'Momentos de su propia línea de tiempo, en sus propias palabras.', 'p', 'mv2-feedsub')}
    <div class="mv2-feed">
  {feed}
    </div>
  </div>
'''

    # ---- photo strip ----
    shots = [
        (A + '01-family-home-group.jpg', 'Family', 'Familia', 'The Feliz family together at home'),
        (A + '02-roberto-adriana-dog.jpg', 'With her father', 'Con su padre', 'Adriana with her father, Dr. Roberto Feliz, at home'),
        (A + '03-adriana-red-blouse.jpg', '', '', 'Adriana outdoors'),
        (A + '04-adriana-young-selfie.jpg', '', '', 'Adriana in her younger years'),
        (A + '05-adriana-event-black.jpg', '', '', 'Adriana at an event'),
        (A + 'adriana-feliz-portrait.jpg', '', '', 'Dr. Adriana Feliz, MD'),
    ]
    shot_html = '\n'.join(
        f'<figure class="mv2-shot"><img src="{src}" alt="{esc(alt)}" loading="lazy">'
        + (t(cap_en, cap_es, 'figcaption') if cap_en else '')
        + '</figure>'
        for src, cap_en, cap_es, alt in shots)
    body += f'''
  <div class="wrap mv2-block">
    {t('Photos', 'Fotos', 'h2', 'mv2-h')}
    <img class="mv2-banner mv2-banner-en" src="{A}banner-en-research.jpg" alt="Adriana Feliz Legacy Fund — HLH Research & Scholarship — Let's stop HLH hyperinflammation">
    <img class="mv2-banner mv2-banner-es" src="{A}banner-es-research.jpg" alt="Fondo Legado Adriana Feliz — Investigación y Becas HLH — Detengamos la hiperinflamación por HLH">
    <div class="mv2-grid">{shot_html}</div>
  </div>
'''

    # ---- closing cards: the fund (Dr. Roberto's message) + services ----
    body += f'''
  <div class="wrap mv2-block"><div class="mv2-duo">
    <div class="mv2-card">
      {t('Adriana Feliz Legacy Fund — HLH Research & Scholarship', 'Fondo Legado Adriana Feliz — Investigación y Becas HLH', 'h3', 'mv2-cardh')}
      {t('A message from her father, Dr. Roberto Feliz', 'Un mensaje de su padre, el Dr. Roberto Feliz', 'p', 'mv2-from')}
      {t('My name is Dr. Roberto Feliz. My daughter, Adriana Feliz, MD, passed away at the age of 35 after a courageous fight for her life in the Intensive Care Unit at Duke University Hospital.',
         'Mi nombre es el Dr. Roberto Feliz. Mi hija, Adriana Feliz, MD, falleció a los 35 años después de una valiente lucha por su vida en la Unidad de Cuidados Intensivos del Hospital Universitario de Duke.', 'p')}
      {t('What took Adriana from us was HLH — hemophagocytic lymphohistiocytosis — a rare and devastating hyperinflammatory condition that medicine still cannot reliably stop. Our family lived how fast it moves, and how few answers there are when a life depends on them.',
         'Lo que nos arrebató a Adriana fue la HLH — linfohistiocitosis hemofagocítica — una condición hiperinflamatoria rara y devastadora que la medicina aún no puede detener de manera confiable. Nuestra familia vivió lo rápido que avanza, y lo pocas que son las respuestas cuando una vida depende de ellas.', 'p')}
      {t('In memory of our beloved Adriana, we want to turn our grief into an act of love for other families.',
         'En memoria de nuestra amada Adriana, queremos convertir nuestro dolor en un acto de amor para otras familias.', 'p')}
      {t('In her memory, this fund now carries two missions under The Dr. Adriana Feliz HLH Research Foundation: of the $50,000 goal, $36,000 funds HLH research, and $12,000 funds the ADRIANA Scholarship — $3,000 each to four medical students every year — with $2,000 covering campaign costs. Let’s stop HLH hyperinflammation.',
         'En su memoria, este fondo ahora tiene dos misiones bajo The Dr. Adriana Feliz HLH Research Foundation: de la meta de $50,000, $36,000 financian la investigación sobre la HLH, y $12,000 financian la Beca ADRIANA — $3,000 para cada uno de cuatro estudiantes de medicina cada año — con $2,000 para los costos de la campaña. Detengamos la hiperinflamación por HLH.', 'p')}
      {t('The campaign is live, and this is a family-led initiative. We will share updates on how the funds are used so that donors can see the difference their generosity makes.',
         'La campaña está activa, y esta es una iniciativa liderada por la familia. Compartiremos actualizaciones sobre cómo se utilizan los fondos, para que los donantes puedan ver la diferencia que hace su generosidad.', 'p')}
      {t('We cannot take away the pain of losing a loved one. But together, we can fund the research that gives the next family a fighting chance — and support the doctors who will carry that fight.',
         'No podemos eliminar el dolor de perder a un ser querido. Pero juntos, podemos financiar la investigación que le dé a la próxima familia una oportunidad de luchar — y apoyar a los médicos que llevarán adelante esa lucha.', 'p')}
      {t('Every donation, large or small, will be deeply appreciated. If you cannot donate, sharing this fundraiser is another meaningful way to help.',
         'Cada donación, grande o pequeña, será profundamente agradecida. Si no puede donar, compartir esta recaudación es otra forma significativa de ayudar.', 'p')}
      {t('May Adriana’s memory live on in every advance this research makes possible, and in every student who heals in her name.',
         'Que la memoria de Adriana viva en cada avance que esta investigación haga posible, y en cada estudiante que sane en su nombre.', 'p')}
      {t('With love and gratitude,', 'Con amor y gratitud,', 'p', 'mv2-sign')}
      {t('Dr. Roberto Feliz and Family', 'Dr. Roberto Feliz y familia', 'p', 'mv2-sign')}
      {t('In loving memory of Adriana Feliz, MD.', 'En memoria de Adriana Feliz, MD.', 'p', 'mv2-sign')}
      {t('$19,808 raised of the $50,000 goal · 102 donors', '$19,808 recaudados de la meta de $50,000 · 102 donantes', 'p', 'mv2-progress')}
      <div class="mv2-cta"><a class="btn btn-gold" href="{GFM}" target="_blank" rel="noopener" data-en="Donate on GoFundMe" data-es="Donar en GoFundMe">{'Donar en GoFundMe' if PAGE_LANG=='es' else 'Donate on GoFundMe'}</a></div>
      <div class="mv2-qr"><img src="assets/images/adriana/qr-gofundme.png" alt="QR — GoFundMe" width="180" height="180" loading="lazy">{t('Scan to donate', 'Escanee para donar', 'p', 'mv2-qrcap')}</div>
    </div>
    <div class="mv2-card">
      {t('Services', 'Servicios', 'h3', 'mv2-cardh')}
      {t('Viewing', 'Velatorio', 'h3', 'mv2-sub')}
      {t('Friday, October 23, 2026 · 5:00–8:00 PM', 'Viernes, 23 de octubre de 2026 · 5:00–8:00 PM', 'p')}
      {t('Dockray & Thomas Funeral Home', 'Dockray & Thomas Funeral Home', 'p', 'mv2-place')}
      {t('455 Washington St, Canton, MA 02021', '455 Washington St, Canton, MA 02021', 'p')}
      {t('Burial service', 'Servicio de entierro', 'h3', 'mv2-sub')}
      {t('Saturday, October 24, 2026 · 10:00 AM', 'Sábado, 24 de octubre de 2026 · 10:00 AM', 'p')}
      {t('Congregational Church of Canton', 'Congregational Church of Canton', 'p', 'mv2-place')}
      {t('1541 Washington St, Canton, MA 02021', '1541 Washington St, Canton, MA 02021', 'p')}
    </div>
  </div></div>
'''

    # ---- page footer: her pages + permanent line ----
    body += f'''
  <div class="wrap mv2-block mv2-foot">
    {t('Her pages', 'Sus páginas', 'h2', 'mv2-h')}
    <div class="hero-ctas mv2-pagelinks">
      <a class="btn btn-navy" href="https://www.facebook.com/adriana.feliz.73" target="_blank" rel="noopener">Facebook — Adriana Feliz</a>
      <a class="btn btn-outline" href="https://www.linkedin.com/in/adriana-feliz-746923139/" target="_blank" rel="noopener">LinkedIn — Adriana Feliz</a>
    </div>
    {t('This page is permanent — her light stays here.', 'Esta página es permanente: su luz permanece aquí.', 'p', 'mv2-permanent')}
    {t('Organized by friends of the Feliz family.', 'Organizado por amigos de la familia Feliz.', 'p', 'mv2-org')}
  </div>
</div>
'''
    return page('In Memory — Dr. Adriana Feliz, MD | Boston Pain Center',
                'En memoria — Dra. Adriana Feliz, MD | Boston Pain Center', 'memorial', body,
                desc_en='A permanent memorial wall for Dr. Adriana Feliz, MD (March 25, 1991 – October 16, 2026): her photos, her own words, her memorial video, and the Adriana Feliz Legacy Fund.',
                desc_es='Un muro conmemorativo permanente para la Dra. Adriana Feliz, MD (25 de marzo de 1991 – 16 de octubre de 2026): sus fotos, sus propias palabras, su video conmemorativo y el Fondo Legado Adriana Feliz.',
                brand=True)

def vision_figure(src, alt_en, alt_es, cap_en, cap_es, wide=False):
    """Bilingual figure for vision imagery. The alt defaults to the page language;
    data-en-aria / data-es-aria let the language toggle swap the accessible name,
    and the visible caption swaps via t() like the rest of the site."""
    alt = alt_es if PAGE_LANG == 'es' else alt_en
    ratio = '21/9' if wide else '3/2'
    return f'''<figure style="margin:0">
  <img src="{src}" alt="{esc(alt)}" aria-label="{esc(alt)}" data-en-aria="{esc(alt_en)}" data-es-aria="{esc(alt_es)}" loading="lazy" style="width:100%;aspect-ratio:{ratio};object-fit:cover;border-radius:14px;display:block;box-shadow:var(--shadow)">
  {t(cap_en, cap_es, 'figcaption', '', 'style="font-size:.86rem;color:var(--muted);margin-top:.6rem;text-align:center"')}
</figure>'''

def build_medical_city(part='vision'):
    body = page_hero('Our Vision', 'Nuestra visión',
        'Medical City of Boston', 'Medical City of Boston',
        'The idea is a single place in Boston where prevention, treatment, recovery, and more complex care sit together, with physicians leading the work side by side.',
        'El centro que estamos construyendo: un solo destino donde la prevención, el tratamiento, la recuperación y el cuidado avanzado conviven — dirigido por médicos, mano a mano.',
        tagline_en='MCB · Made to Measure · Free to Choose · Boston',
        tagline_es='MCB · Hecho a Medida · Libre de Elegir · Boston')
    body += (f'''
<section><div class="wrap">
  <div style="margin-bottom:36px">{vision_figure('assets/images/medcity/campus-dawn.jpg',
    'Concept rendering of the future Medical City of Boston campus at dawn — pavilions and terraced gardens above the river, with the Boston skyline behind',
    'Representación conceptual del futuro campus de Medical City of Boston al amanecer — pabellones y jardines en terrazas sobre el río, con el horizonte de Boston detrás',
    'Concept rendering of Medical City of Boston at dawn: pavilions and gardens as we imagine them.',
    'Representación conceptual — Medical City of Boston tal como se concibe: un campus luminoso de pabellones y jardines curativos, al amanecer.', wide=True)}</div>
<div class="two-col"><div>
  {t('Why a medical city', 'Por qué una ciudad médica', 'span', 'eyebrow')}
  {t('Care today is scattered. We want to bring it together.', 'Hoy el cuidado está fragmentado. Lo estamos construyendo completo.', 'h2')}
  <div class="gold-rule"></div>
  {t('Anyone who has been seriously ill knows the routine. One office, then another. The same story told at every door, while the people treating you rarely work from the same plan. Medical City of Boston is our answer to that: the specialties, the services, and the human support a patient needs, gathered in one place and working from one plan.',
     'Los pacientes con condiciones complejas pasan de consultorio en consultorio, repitiendo su historia en cada puerta, mientras quienes los tratan rara vez comparten un solo plan. Medical City of Boston es nuestra respuesta: un único centro donde las especialidades, los servicios avanzados y el apoyo humano que un paciente necesita se reúnen en un solo lugar, bajo un plan coordinado.', 'p')}
  {t('For now it is a vision in development. It will have to be designed, built, and earned step by step. The care we give today at Boston Pain Clinic is where it starts.',
     'Es una visión en desarrollo — que se diseña, se construye y se gana paso a paso. El cuidado que hoy brindamos en Boston Pain Clinic es donde comienza.', 'p')}
</div><div>
  <div class="card">{t('Presented by', 'Presentado por', 'h3')}
  {t('Medical City of Boston is the hub vision of Dr. Roberto Feliz and Dr. Mohammed Morgan, presented by Boston Pain Clinic and IEC, Inc.', 'Medical City of Boston es la visión central del Dr. Roberto Feliz y el Dr. Mohammed Morgan, presentada por Boston Pain Clinic e IEC, Inc.', 'p')}
  {t('Between them they bring more than 50 years of healthcare experience, in the United States and internationally. One career is rooted in Boston practice; the other has worked across borders. The vision brings both together.', 'Se construye sobre sus más de 50 años combinados de experiencia en salud, nacional e internacional — práctica nacional con raíces en Boston y trabajo internacional a través de fronteras, reunidos en una sola ciudad del cuidado.', 'p')}
  </div>
  <div class="card" style="margin-top:18px;text-align:center">{t('The scale of the vision', 'La escala de la visión', 'h3')}
  <p style="font-size:2rem;font-weight:800;margin:.2rem 0">400,000 <span data-en="sq ft" data-es="pies²">{'pies²' if PAGE_LANG=='es' else 'sq ft'}</span></p>
  {t('At full build-out we picture 400,000 square feet. That is the scale it takes to hold a patient’s whole course of care under one roof.', 'En su desarrollo completo, Medical City of Boston se concibe como una ciudad médica de 400,000 pies cuadrados — un centro con el tamaño para albergar todo el recorrido del cuidado bajo un mismo techo.', 'p')}
  </div>
</div></div></div></section>
<section class="section-alt"><div class="wrap">
  {t('Vision', 'Visión', 'span', 'eyebrow')}
  {t('What we see', 'Lo que vemos', 'h2')}<div class="gold-rule"></div>
  {t('Picture a place where prevention, treatment, recovery, and complex care are not in separate buildings across town. The patient is known by name. The services talk to each other. Nobody faces a hard illness alone. Neighborhood clinics across the region would feed one central hub, so care can start near home and continue at a higher level without starting over. Inside the city, a dedicated Right to Try Infirmary would serve people with complex, refractory, or life-threatening conditions who have run out of ordinary options, and it would explore what remains with discipline, honesty, and dignity. Research and teaching would run alongside the care, including the mission of Dr.Adriana Feliz Foundation,Inc to find answers for HLH, so that what is learned in Boston can reach patients elsewhere.',
     'Visualizamos un solo destino donde la prevención, el tratamiento, la recuperación y el cuidado avanzado conviven — una ciudad médica donde cada paciente es conocido, cada servicio está conectado y nadie enfrenta una enfermedad compleja sin un equipo a su lado. Las clínicas de barrio de toda la región alimentarán un centro principal, para que el cuidado comience cerca de casa y continúe, sin interrupción, al más alto nivel. Dentro de la ciudad, un Right to Try Infirmary dedicado atenderá a pacientes con condiciones complejas, refractarias o potencialmente mortales que han agotado las opciones ordinarias — explorando las posibilidades que quedan con disciplina, honestidad y dignidad. Y junto al cuidado, avanzarán la investigación y la educación — incluyendo la misión de Dr.Adriana Feliz Foundation,Inc de encontrar respuestas para la HLH — para que lo que se aprenda en Boston llegue a pacientes en todas partes.', 'p', 'lead')}
  <div class="grid grid-3" style="margin:0 0 22px">
    {vision_figure('assets/images/medcity/atrium.jpg',
    'Concept rendering of the central healing hall — a light-filled atrium with trees, gardens, and a reflecting pool',
    'Representación conceptual del salón central de sanación — un atrio lleno de luz con árboles, jardines y un estanque de reflejo',
    'Concept rendering of the central hall, with light and gardens at the heart of the campus.',
    'Representación conceptual — el salón de sanación: luz y jardines en el corazón de la ciudad.')}
    {vision_figure('assets/images/medcity/garden.jpg',
    'Concept rendering of a healing garden courtyard with a reflecting pool, between brick-and-glass pavilions',
    'Representación conceptual de un jardín curativo con un estanque de reflejo, entre pabellones de ladrillo y cristal',
    'Concept rendering of a garden courtyard between the pavilions.',
    'Representación conceptual — jardines curativos entre los pabellones.')}
    {vision_figure('assets/images/medcity/infirmary.jpg',
    'Concept rendering of a Right to Try Infirmary suite — calm advanced care with warm wood, family seating, and a garden view',
    'Representación conceptual de una suite del Right to Try Infirmary — cuidado avanzado y sereno, con madera cálida, espacio para la familia y vista al jardín',
    'Concept rendering of the Right to Try Infirmary, with room for family to stay close.',
    'Representación conceptual — el Right to Try Infirmary: cuidado avanzado, con espacio para la familia.')}
  </div>
  <div class="grid grid-2">
    <div class="card">{t('Care for the whole person', 'Cuidado integral de la persona completa', 'h3')}{t('Prevention, diagnosis, treatment, rehabilitation, and recovery should not feel like separate stops on a bus route. Here they would be one continuous plan, built around the person and the family around them.', 'La prevención, el diagnóstico, el tratamiento, la rehabilitación y la recuperación no son paradas separadas. En la ciudad médica son un solo plan continuo, construido alrededor de la persona completa — cuerpo, mente y familia.', 'p')}</div>
    <div class="card">{t('Close to home first', 'Un centro, puertas en los barrios', 'h3')}{t('Neighborhood clinics would bring care close to home and feed one central hub. A patient could start nearby and, if the condition demanded more, continue at the highest level without telling the whole story again.', 'Una red de clínicas de barrio acerca el cuidado al hogar y alimenta un centro principal — para que el paciente pueda comenzar cerca y, cuando su condición lo exige, continuar al más alto nivel sin empezar de nuevo.', 'p')}</div>
    <div class="card">{t('The Right to Try Infirmary', 'El Right to Try Infirmary', 'h3')}{t('This would be a dedicated division for patients whose conditions are complex, refractory, or life-threatening, and who have run out of ordinary options. The name describes a mission, not a promise. Every remaining possibility would be weighed against the evidence, with informed consent.', 'Una división dedicada de cuidado avanzado para pacientes con condiciones complejas, refractarias o potencialmente mortales que han agotado las opciones ordinarias. Su nombre describe una misión — explorar las opciones restantes — nunca una promesa: cada posibilidad se evalúa con disciplina, evidencia y consentimiento informado.', 'p')}</div>
    <div class="card">{t('Research and education', 'Investigación y educación', 'h3')}{t('Good care learns. Research and teaching would advance alongside treatment, including the HLH research mission of Dr.Adriana Feliz Foundation,Inc, carried in memory of Dr. Adriana Feliz. Each patient should benefit from what the last one taught us.', 'Un cuidado que aprende. La investigación y la enseñanza avanzan junto al tratamiento — incluyendo la misión de investigación sobre HLH de Dr.Adriana Feliz Foundation,Inc, llevada en memoria de la Dra. Adriana Feliz — para que cada paciente se beneficie de lo que el anterior nos enseñó.', 'p')}</div>
  </div>
</div></section>
''' if part == 'vision' else '') + ('' if part == 'vision' else f'''
<section><div class="wrap">
  {t('Mission', 'Misión', 'span', 'eyebrow')}
  {t('What we are here to do', 'Lo que estamos aquí para hacer', 'h2')}<div class="gold-rule"></div>
  {t('Our mission is to build that city of care in Boston. Physicians would lead it, working side by side, and its doors would be open to the communities we serve, including the Latino and working families who have always been at the heart of our practice. Each patient would follow one personal plan before, during, and after treatment, carried by a single team that knows their name and their history. And when illness is at its most advanced, dignity and family stay at the center. Always.',
     'Nuestra misión es construir esa ciudad del cuidado en Boston: medicina coordinada, dirigida por médicos, practicada mano a mano. Abriremos las puertas del cuidado avanzado a las comunidades a las que servimos — incluyendo a las familias latinas y trabajadoras que siempre han estado en el corazón de nuestra práctica. Cada paciente seguirá un solo plan personal — antes, durante y después del tratamiento — llevado por un único equipo que conoce su nombre, su historia y sus metas. Y cuando la enfermedad esté más avanzada, mantendremos la dignidad y a la familia en el centro del cuidado, siempre.', 'p', 'lead')}
  <div class="grid grid-2">
    <div class="card">{t('Led by physicians, side by side', 'Dirigido por médicos, mano a mano', 'h3')}{t('Dr. Roberto Feliz and Dr. Mohammed Morgan would lead the care themselves and answer for it, with one team around each patient.', 'Los médicos dirigen el cuidado y responden por él — el Dr. Roberto Feliz y el Dr. Mohammed Morgan, mano a mano, con un solo equipo alrededor de cada paciente.', 'p')}</div>
    <div class="card">{t('Access for our communities', 'Acceso para nuestras comunidades', 'h3')}{t('Complex care should not belong only to people who can travel for it. It belongs in the communities we serve, including Latino and working families, in English and Spanish, explained plainly and close to home.', 'El cuidado avanzado pertenece a las comunidades a las que servimos — incluyendo a las familias latinas y trabajadoras. Atención en inglés y español, explicada en lenguaje claro, cerca de casa.', 'p')}</div>
    <div class="card">{t('One personal plan', 'Un solo plan personal', 'h3')}{t('One plan, from the first visit through recovery. No repeating your story at every door. No lost threads. Nobody left to navigate the system alone.', 'Antes, durante y después del tratamiento, cada paciente sigue un solo plan personal — sin historias repetidas, sin hilos perdidos, sin nadie navegando el sistema solo.', 'p')}</div>
    <div class="card">{t('Dignity and family at the center', 'La dignidad y la familia en el centro', 'h3')}{t('When care gets complicated, dignity is not a decoration. Family nearby, honest conversation, real comfort: that is how we intend to practice.', 'Especialmente en el cuidado avanzado, la dignidad no es un extra. La presencia de la familia, la conversación honesta y el consuelo están en el centro de cómo practicaremos.', 'p')}</div>
  </div>
  <div class="notice notice-info" style="margin-top:26px"><h4 data-en="Where the vision stands" data-es="Dónde está la visión">Dónde está la visión</h4>
  <p data-en="{esc('To be clear about where things stand: Medical City of Boston is still a vision in development. It is not open, and no services are offered under its name today. Care is available now at Boston Pain Clinic, and every patient we serve today is part of building toward it.')}" data-es="{esc('Medical City of Boston es una visión en desarrollo. Aún no está abierto y hoy no se ofrece ningún servicio bajo su nombre. La atención está disponible ahora en Boston Pain Clinic — y cada paciente que atendemos hoy es parte de construir hacia ella.')}">{'Medical City of Boston es una visión en desarrollo. Aún no está abierto y hoy no se ofrece ningún servicio bajo su nombre. La atención está disponible ahora en Boston Pain Clinic — y cada paciente que atendemos hoy es parte de construir hacia ella.' if PAGE_LANG=='es' else 'To be clear about where things stand: Medical City of Boston is still a vision in development. It is not open, and no services are offered under its name today. Care is available now at Boston Pain Clinic, and every patient we serve today is part of building toward it.'}</p></div>
  <div style="margin-top:26px">{vision_figure('assets/images/medcity/boston-skyline.jpg',
    'Photograph of Boston at dusk — the John Hancock Tower and Back Bay above the Charles River',
    'Fotografía de Boston al atardecer — la torre John Hancock y Back Bay sobre el río Charles',
    'Boston, Massachusetts, the city this vision calls home. Photograph: Andrés García, via Pexels.',
    'Boston, Massachusetts — la ciudad que esta visión llama hogar. (Fotografía: Andrés García, vía Pexels.)')}</div>
</div></section>
{cta_band('Care today, at Boston Pain Clinic', 'Atención hoy, en Boston Pain Clinic',
          'The vision is still being built. The care is already here. Request a consultation with our physicians.',
          'La visión se está construyendo. La atención ya está aquí — solicite una consulta con nuestros médicos.')}
''')
    if part == 'vision':
        body += f'''
<section><div class="wrap" style="text-align:center">
  {t('Our mission', 'Nuestra misión', 'span', 'eyebrow')}
  {t('What we are here to do', 'Lo que estamos aquí para hacer', 'h2')}
  <p><a class="btn btn-teal" href="medical-city-mission.html" data-en="Read the mission" data-es="Leer la misión">{'Leer la misión' if PAGE_LANG=='es' else 'Read the mission'}</a></p>
</div></section>
'''
        return page('Medical City of Boston — Vision | Boston Pain Center', 'Medical City of Boston — Visión | Boston Pain Center', 'medcity', body,
                desc_en='Medical City of Boston, the hub vision of Dr. Roberto Feliz and Dr. Mohammed Morgan, presented by Boston Pain Clinic and IEC, Inc.',
                desc_es='Medical City of Boston — la visión central del Dr. Roberto Feliz y el Dr. Mohammed Morgan, presentada por Boston Pain Clinic e IEC, Inc. Visión.')
    # mission part: hero already rendered; retitle via page() below
    return page('Medical City of Boston — Mission | Boston Pain Center', 'Medical City of Boston — Misión | Boston Pain Center', 'medcity', body,
                desc_en='The mission behind Medical City of Boston, presented by Boston Pain Clinic and IEC, Inc.',
                desc_es='Medical City of Boston — la visión central del Dr. Roberto Feliz y el Dr. Mohammed Morgan, presentada por Boston Pain Clinic e IEC, Inc. Visión y misión.')

# ============================ PHYSICIANS ============================
def physician_page(slug, name, initials, extra_sections_en_es, photo=None):
    secs = ''
    for h_en, h_es, b_en, b_es in extra_sections_en_es:
        secs += f'''<div class="card">{t(h_en, h_es, 'h3')}{t(b_en, b_es, 'p')}{verify_badge()}</div>'''
    body = page_hero('Our Physicians', 'Nuestros médicos', name, name,
        'Physician at Boston Pain Center.',
        'Médico — Boston Pain Center. La biografía completa y las credenciales se publican después de la verificación.')
    if photo:
        portrait_html = f'<img class="phys-photo" src="{photo}" alt="{name} — Boston Pain Center">'
        notice_html = ''
    else:
        portrait_html = f'<div class="monogram lg">{initials}</div>'
        notice_html = '''<div class="notice notice-demo" style="margin-top:1rem"><p style="margin:0" data-en="" data-es="Imagen provisional. Aquí aparecerá un retrato profesional verificado.">''' + ('Imagen provisional. Aquí aparecerá un retrato profesional verificado.' if PAGE_LANG=='es' else '') + '''</p></div>'''
    body += f'''
<section><div class="wrap"><div class="two-col"><div>
  <div class="card doc-card" style="text-align:left;display:flex;gap:24px;align-items:center;flex-wrap:wrap">
    {portrait_html}
    <div>{t(name, name, 'h2')}
    {t('Physician — Boston Pain Center', 'Médico — Boston Pain Center', 'p', 'doc-role')}
    {verify_badge()}
    {notice_html}
    </div>
  </div>
  <div class="grid grid-2" style="margin-top:22px">{secs}</div>
</div>
<div>
  <div class="card">{t('Schedule with '+name, 'Agendar con '+name, 'h3')}
  {t('You can be seen in person, or by telehealth when that fits your case.',
     'Consultas disponibles en persona y por telesalud, cuando sea apropiado.', 'p')}
  <a class="btn btn-gold" href="booking.html" data-en="Request a Consultation" data-es="Solicitar una consulta">{'Solicitar una consulta' if PAGE_LANG=='es' else 'Request a Consultation'}</a></div>
  <div class="card" style="margin-top:18px">{t('A note on credentials', 'Una nota sobre las credenciales', 'h3')}
  {t('We publish titles, training, certifications, affiliations, and licensing only after verification. Until verified information appears here, nothing on this page should be read as a credential claim.',
     'Títulos, formación, certificaciones, afiliaciones y licencias se publican solo después de la verificación. Nada en esta página debe interpretarse como una credencial hasta que aparezca aquí la información verificada.', 'p')}</div>
</div></div></div></section>
'''
    return page(name + ' | Boston Pain Center', name + ' | Boston Pain Center', slug, body,
                desc_en=name + ' — physician profile at Boston Pain Center.',
                desc_es=name + ' — perfil médico en Boston Pain Center (biografía verificada pendiente).')

def build_roberto():
    return physician_page('roberto', 'Dr. Roberto Feliz', 'RF', [
        ('Biography', 'Biografía',
         '',
         'Biografía verificada pendiente — esta sección describirá los antecedentes, la formación y el enfoque clínico del Dr. Roberto Feliz después de la revisión.'),
        ('Clinical interests', 'Intereses clínicos',
         'Outside the clinic, Dr. Feliz hosts the weekly Dr. Feliz Podcast and records the daily video tips.',
         'Se publican después de la verificación. El Dr. Feliz presenta el podcast semanal Dr. Feliz y la serie diaria de consejos en video.'),
        ('Procedures & services', 'Procedimientos y servicios',
         '',
         'Aquí aparecerá una lista verificada de procedimientos y servicios.'),
        ('Media & education', 'Medios y educación',
         'He hosts the weekly podcast and the daily video tips, with new content every week.',
         'Presentador del podcast semanal y educador de los consejos diarios en video — contenido nuevo cada semana.'),
    ], photo='assets/images/roberto-feliz-portrait.jpg')

def build_eddie():
    return physician_page('eddie', 'Dr. Eddie Feliz', 'EF', [
        ('Biography', 'Biografía',
         '',
         'Biografía verificada pendiente — esta sección describirá los antecedentes, la formación y el enfoque clínico del Dr. Eddie Feliz después de la revisión.'),
        ('Clinical interests', 'Intereses clínicos',
         '',
         'Se publican después de la verificación.'),
        ('Telehealth & second opinions', 'Telesalud y segundas opiniones',
         '',
         'La disponibilidad para visitas por telesalud y revisiones de segunda opinión se indicará aquí después de la verificación.'),
        ('Procedures & services', 'Procedimientos y servicios',
         '',
         'Aquí aparecerá una lista verificada de procedimientos y servicios.'),
    ])

# ============================ SERVICE PAGES ============================
SERVICE_COPY_EN = {
    # English side copy varies by page so service pages do not read as one
    # template. The Spanish strings in service_page stay exactly as they were.
    'pain': ('Tell us where it hurts and how long it has been going on. We will talk through your options together, and second opinions for international patients are welcome too.',
             'Nothing here starts with a procedure. It starts with a physician sitting down, examining you, and evaluating your case. What you read on this site is education, not medical advice for your situation.',
             'Pain management in Hyde Park, Boston: careful evaluation first, then a plan that may include image-guided procedures, rehabilitation, or medication.'),
    'prp': ('Thinking about PRP? Bring your imaging and your questions, and we will tell you plainly whether it fits your case. International patients can ask for a second opinion too.',
            'A physician evaluates you before any PRP discussion goes further. This page is education, not medical advice for your situation.',
            'PRP therapy at Boston Pain Center: platelet-rich plasma from your own blood for selected tendon, ligament, and joint conditions.'),
    'stem': ('Questions about stem cell options are welcome here, including hard ones about evidence and legality. International patients can request a second opinion as well.',
             'Every case begins with an in-person physician evaluation. What you read here is education, not medical advice for your situation.',
             'Stem cell therapy, explained honestly: the science, the current evidence, FDA regulation, and who may be a candidate.'),
    'exosome': ('If you have read claims about exosomes elsewhere, bring them in. We will go through what is known and what is not, and international second opinions are welcome.',
                'Exosome discussions here start with a physician evaluation, never with a sale. This page is education, not medical advice for your situation.',
                'Exosomes explained: what these cell messengers are, why treatment use is still investigational, and how regulation applies.'),
    'peptide': ('Curious whether a peptide could fit your case? That conversation starts with your history and your labs, not with a product list. International second opinions are welcome too.',
                'A physician reviews your case before any peptide option is discussed. What you read here is education, not medical advice for your situation.',
                'Peptide therapy at Boston Pain Center: what peptides are, off-label uses, safety questions, and why evaluation comes first.'),
    'ketamine': ('If other approaches have not been enough, ask us whether ketamine infusion belongs in the conversation. Screening comes first, and international second opinions are welcome.',
                 'No infusion happens without screening and a physician’s judgment that it is appropriate. This page is education, not medical advice for your situation.',
                 'Ketamine infusion center in Boston: screening, monitored sessions, off-label use for selected pain and mood conditions, and aftercare.'),
    'crps': ('Living with CRPS, or told you might have it? Come in with your records and let us look at the whole picture. Second opinions for international patients are welcome too.',
             'CRPS care here starts with a careful in-person evaluation. What you read on this site is education, not medical advice for your situation.',
             'CRPS care in Boston: clinical diagnosis, coordinated treatment, second opinions, and a printable preparation checklist.'),
}

def service_page(active, eyebrow_en, eyebrow_es, h1_en, h1_es, lead_en, lead_es,
                 sections, faqs, notice_kind=None, guides=None, cta_service='consult_new'):
    cta_en, note_en, desc_en = SERVICE_COPY_EN.get(active, (
        'Tell us what is going on, and we will talk through your options together. Second opinions for international patients are welcome, too.',
        'Every plan here starts the same way: a physician sits down with you and evaluates your case. What you read on this site is education, not medical advice for your situation.',
        lead_en))
    body = page_hero(eyebrow_en, eyebrow_es, h1_en, h1_es, lead_en, lead_es)
    secs = ''
    for h_en, h_es, b_en, b_es in sections:
        secs += f'''<div class="card">{t(h_en, h_es, 'h3')}{t(b_en, b_es, 'p')}</div>'''
    if guides:
        glinks = ''.join(f'<li><a href="{h}" data-en="{esc(l_en)}" data-es="{esc(l_es)}">{esc(l_es if PAGE_LANG=="es" else l_en)}</a></li>' for h, l_en, l_es in guides)
        secs += f'''<div class="card">{t('Preparation guides', 'Guías de preparación', 'h3')}<ul>{glinks}</ul></div>'''
    notice = reg_notice(notice_kind) if notice_kind else ''
    body += f'''
<section><div class="wrap"><div class="two-col"><div>
  {notice}
  <div class="grid grid-2">{secs}</div>
  <div style="margin-top:28px">{t('Frequently asked questions', 'Preguntas frecuentes', 'h2')}{faq(faqs)}</div>
</div><div>
  <div class="card">{t('Take the next step', 'Dé el siguiente paso', 'h3')}
  {t(cta_en,
     'Solicite una consulta para discutir sus opciones — incluyendo segundas opiniones para pacientes internacionales.', 'p')}
  <a class="btn btn-gold" href="booking.html" data-en="Request a Consultation" data-es="Solicitar una consulta">{'Solicitar una consulta' if PAGE_LANG=='es' else 'Request a Consultation'}</a>
  <div style="margin-top:.8rem"><a href="second-opinions.html" data-en="Or request a second opinion →" data-es="O solicite una segunda opinión →">{'O solicite una segunda opinión →' if PAGE_LANG=='es' else 'Or request a second opinion →'}</a></div></div>
  <div class="card" style="margin-top:18px">{t('Good to know', 'Conviene saber', 'h3')}
  {t(note_en,
     'Todo plan comienza con una evaluación médica individualizada. El contenido educativo de este sitio no es consejo médico para su situación específica.', 'p')}</div>
</div></div></div></section>
'''
    return page(h1_en + ' | Boston Pain Center', h1_es + ' | Boston Pain Center', active, body,
                desc_en=desc_en, desc_es=lead_es)

def build_pain():
    return service_page('pain', 'Pain Management', 'Manejo del dolor',
        'Pain management', 'Manejo integral del dolor',
        'It starts with a careful evaluation. Only then do we talk about a plan, which may involve a procedure, rehabilitation, medication, or a mix of the three.',
        'Primero una evaluación cuidadosa — luego un plan coordinado que puede incluir procedimientos intervencionistas, rehabilitación y manejo de medicamentos.',
        [
            ('Evaluation', 'Evaluación',
             'We take a full history and examine you, and we read your prior imaging, procedure reports, and treatment records. There is no point repeating what has already been tried.',
             'Su visita comienza con un historial y examen exhaustivos, además de la revisión de imágenes, procedimientos y tratamientos previos — para que el plan se base en lo que ya se conoce.'),
            ('Interventional care', 'Cuidado intervencionista',
             'For some patients, an image-guided procedure can reach the source of the pain. It is never the whole plan by itself, and we go over the benefits, the risks, and the alternatives first.',
             'Cuando es apropiado, los procedimientos guiados por imagen pueden tratar la fuente del dolor como parte de un plan más amplio — siempre discutiendo beneficios, riesgos y alternativas.'),
            ('Keeping everyone informed', 'Seguimiento coordinado',
             'Your primary care physician, your specialists, and your therapists should know what we are doing. We coordinate with them and change the plan as we see how you respond.',
             'Coordinamos con su médico primario, especialistas y terapeutas, y ajustamos el plan según su respuesta en el tiempo.'),
            ('Medication, used carefully', 'Manejo responsable de medicamentos',
             'Medication can help, and it can also cause harm. We use it as one part of the plan, watch for interactions, and keep your goals in view.',
             'Uso cuidadoso y monitoreado de medicamentos como una parte del plan — con atención a la seguridad, las interacciones y sus objetivos.'),
        ],
        [
            ('What should I bring to my first visit?', '¿Qué debo llevar a mi primera visita?',
             'Bring what you have: MRI, X-ray, or CT images, procedure reports, a medication list, and records from earlier pain treatment. The more we can read before we examine you, the better the visit goes.',
             'Imágenes previas (resonancia, rayos X, tomografía), informes de procedimientos, una lista de medicamentos y registros de tratamientos previos nos ayudan a evaluarle eficientemente.'),
            ('Will I need a procedure?', '¿Necesitaré un procedimiento?',
             'Not necessarily. A procedure is one tool among several. Your physician will recommend only what fits your evaluation, and will explain the alternatives either way.',
             'No necesariamente. Los procedimientos son una herramienta entre varias; su médico recomendará solo lo que corresponda a su evaluación y le explicará las alternativas.'),
            ('Do you treat my condition?', '¿Tratan mi condición?',
             'We evaluate a wide range of painful conditions. The honest way to find out whether we can help is a consultation.',
             'Evaluamos una amplia gama de condiciones dolorosas. Una consulta es la forma correcta de determinar si nuestro cuidado se adapta a su situación.'),
        ])

def build_regen_hub():
    cards = [
        ('prp-therapy.html', 'PRP Therapy', 'Terapia PRP', 'Platelet-rich plasma from your own blood. Who may be a candidate, and the questions patients ask most.', 'Plasma rico en plaquetas — candidatura, usos y preguntas frecuentes.'),
        ('stem-cell-therapy.html', 'Stem Cell Therapy', 'Terapia con células madre', 'What stem cell approaches can and cannot do today, and where the FDA draws the line.', 'Resumen educativo con orientación regulatoria.'),
        ('exosome-therapy.html', 'Exosome Therapy', 'Terapia con exosomas', 'A new and still investigational area. We explain it carefully, including what is not known.', 'Un área emergente y de investigación — explicada con cuidado.'),
        ('peptide-therapy.html', 'Peptide Therapy', 'Terapia con péptidos', 'Peptides, considered case by case, with the rules explained before anything else.', 'Consulta individualizada con claridad regulatoria.'),
    ]
    ch = '\n'.join(f'''<div class="card"><h3 data-en="{esc(en)}" data-es="{esc(es)}">{esc(es if PAGE_LANG=='es' else en)}</h3>
      <p data-en="{esc(den)}" data-es="{esc(des)}">{esc(des if PAGE_LANG=='es' else den)}</p>
      <a class="card-link" href="{h}" data-en="Learn more →" data-es="Más información →">{'Más información →' if PAGE_LANG=='es' else 'Learn more →'}</a></div>'''
      for h, en, es, den, des in cards)
    body = page_hero('Regenerative Medicine', 'Medicina regenerativa',
        'Regenerative medicine, without the sales pitch', 'Medicina regenerativa, explicada con honestidad',
        'What PRP, stem cell, exosome, and peptide therapies actually are, who they may suit, and what the regulations allow. No hype.',
        'Educación sobre terapias de PRP, células madre, exosomas y péptidos — qué son, para quién pueden ser adecuadas y las regulaciones que las rigen.')
    body += f'''
<section><div class="wrap">
  <div class="notice notice-regulatory"><h4 data-en="Our approach to regenerative care" data-es="Nuestro enfoque del cuidado regenerativo">Nuestro enfoque del cuidado regenerativo</h4>
  <p data-en="Regenerative medicine is promising, and it is also uncertain, and it is regulated. All three things are true at once. Before any decision, we explain who may be a candidate, what the evidence shows, and where the limits are. We never promise outcomes." data-es="La medicina regenerativa es prometedora — y también conlleva incertidumbres y regulaciones reales. Explicamos claramente la candidatura, la evidencia y los límites antes de cualquier decisión, y nunca prometemos resultados.">{'La medicina regenerativa es prometedora — y también conlleva incertidumbres y regulaciones reales. Explicamos claramente la candidatura, la evidencia y los límites antes de cualquier decisión, y nunca prometemos resultados.' if PAGE_LANG=='es' else 'Regenerative medicine is promising, and it is also uncertain, and it is regulated. All three things are true at once. Before any decision, we explain who may be a candidate, what the evidence shows, and where the limits are. We never promise outcomes.'}</p></div>
  <div class="grid grid-2" style="margin-top:8px">{ch}</div>
</div></section>
{cta_band('Wondering whether any of this fits you?', '¿Se pregunta si el cuidado regenerativo es para usted?',
          'Start with an evaluation. We will talk openly about whether you are a candidate, what the evidence says, and what else could be done instead.',
          'Comience con una evaluación médica — candidatura, evidencia y alternativas discutidas abiertamente.')}
'''
    return page('Regenerative Medicine | Boston Pain Center', 'Medicina regenerativa | Boston Pain Center', 'regen-overview', body,
                desc_en='Honest education on PRP, stem cell, exosome, and peptide therapies at Boston Pain Center in Boston.',
                desc_es='Educación sobre PRP, células madre, exosomas y péptidos en Boston Pain Center.')

def build_prp():
    return service_page('prp', 'Regenerative Medicine', 'Medicina regenerativa',
        'PRP therapy', 'Terapia PRP',
        'PRP takes a concentrated portion of your own blood and places it where tissue needs help repairing itself. It is used for selected tendon, ligament, and joint problems.',
        'El plasma rico en plaquetas utiliza una porción concentrada de su propia sangre para apoyar los procesos naturales de reparación del cuerpo en condiciones musculoesqueléticas seleccionadas.',
        [
            ('How it works', 'Cómo funciona',
             'We draw a small sample of your blood and spin it down to concentrate the platelets. Those platelets are then placed at the target area, often with imaging to guide the needle.',
             'Se procesa una pequeña muestra de sangre para concentrar las plaquetas, que luego se colocan con precisión en el área objetivo — a menudo con guía de imagen.'),
            ('Common musculoskeletal uses', 'Usos musculoesqueléticos comunes',
             'Tendon, ligament, and joint conditions are where PRP comes up most often. Whether it fits your case depends on the current evidence, and your physician will review that with you.',
             'El PRP se discute con mayor frecuencia para condiciones de tendones, ligamentos y articulaciones. Su médico revisará si su caso específico se ajusta a la evidencia actual.'),
            ('Are you a candidate?', 'Evaluación de candidatura',
             'Not everyone is. Your history, the examination, your imaging, and what you have already tried all count, and we discuss the alternatives openly before deciding.',
             'No todos son candidatos. El historial, el examen, las imágenes y los tratamientos previos influyen en la decisión — discutida abiertamente con alternativas.'),
            ('What to expect', 'Qué esperar',
             'The visit itself is usually brief and done in the office. At your consultation, your physician will explain how to prepare, what aftercare looks like, and how long results realistically take.',
             'La visita suele ser breve y en el consultorio. Su médico le explicará la preparación, los cuidados posteriores y los plazos realistas en su consulta.'),
        ],
        [
            ('Is PRP painful?', '¿Es doloroso el PRP?',
             'Most patients describe brief, manageable discomfort. Your physician will go over comfort measures before the procedure.',
             'La mayoría de los pacientes reportan una molestia breve y manejable. Su médico discutirá las medidas de confort para el procedimiento.'),
            ('How many sessions are typical?', '¿Cuántas sesiones son típicas?',
             'It depends on the condition and on how you respond. Your physician will outline a proposed course, then adjust it based on your response.',
             'Los planes varían según la condición y la respuesta. Su médico le presentará un curso propuesto — y lo ajustará según su respuesta.'),
            ('Are results guaranteed?', '¿Los resultados están garantizados?',
             'No. People respond differently, and anyone who guarantees a result is selling something. We talk about realistic expectations instead.',
             'No. Las respuestas varían entre personas, y discutimos expectativas realistas en lugar de promesas.'),
        ],
        guides=[('guides/prp-preparation-guide.html', 'PRP preparation guide (printable)', 'Guía de preparación para PRP (imprimible)')])

def build_stem():
    return service_page('stem', 'Regenerative Medicine', 'Medicina regenerativa',
        'Stem cell therapy', 'Terapia con células madre',
        'Stem cell approaches, explained plainly: the science behind them, what the evidence shows today, and the regulations that govern their use.',
        'Un resumen educativo de los enfoques basados en células madre: la ciencia, la evidencia actual y las regulaciones que rigen su uso.',
        [
            ('The science in plain language', 'La ciencia en lenguaje claro',
             'Stem cells are the body’s raw-material cells. They can develop into more specialized cell types, and researchers are studying how they might support tissue repair.',
             'Las células madre son las células primarias del cuerpo con la capacidad de convertirse en tipos de células más especializadas. La investigación explora cómo pueden apoyar la reparación de tejidos.'),
            ('Evidence and investigational status', 'Evidencia y estado de investigación',
             'Many applications are still investigational. That means studied, but not yet established as standard care. We will explain where the evidence stands for your specific question.',
             'Muchas aplicaciones siguen siendo de investigación: estudiadas, pero aún no establecidas como cuidado estándar. Explicamos el estado de la evidencia para su pregunta específica.'),
            ('Candidate evaluation', 'Evaluación de candidatura',
             'First comes a physician evaluation: your diagnosis, prior treatments, and goals, and whether a stem cell related approach is appropriate and lawful in your case.',
             'Primero una evaluación médica — diagnóstico, tratamientos previos, objetivos y si un enfoque relacionado con células madre es apropiado y legal en su caso.'),
        ],
        [
            ('Is stem cell therapy FDA approved?', '¿La terapia con células madre está aprobada por la FDA?',
             'A small number of cell-based products are FDA-approved for specific uses. Many other applications are investigational. Your physician will explain which category your situation falls into.',
             'Un pequeño número de productos basados en células están aprobados por la FDA para usos específicos; muchas otras aplicaciones son de investigación. Su médico le explicará qué aplica a su situación.'),
            ('Why do regulations matter here?', '¿Por qué importan las regulaciones aquí?',
             'Because they protect patients. We offer stem cell related evaluation and care only where it is appropriate under applicable law.',
             'Porque protegen a los pacientes. Ofrecemos evaluación y cuidado relacionados con células madre solo cuando es apropiado según la ley aplicable.'),
        ],
        notice_kind='stem')

def build_exosome():
    return service_page('exosome', 'Regenerative Medicine', 'Medicina regenerativa',
        'Exosome therapy', 'Terapia con exosomas',
        'Exosomes are tiny messengers that cells use to signal each other. As a treatment area, this is new and investigational, and we explain it that way.',
        'Los exosomas son pequeños mensajeros entre células — un área emergente y de investigación de la ciencia regenerativa que explicamos con cuidado.',
        [
            ('What exosomes are', 'Qué son los exosomas',
             'Exosomes are nano-sized vesicles released by cells. They carry signals involved in communication and repair, and research interest in them is growing fast.',
             'Los exosomas son vesículas de tamaño nanométrico liberadas por las células que transportan señales involucradas en procesos de comunicación y reparación. El interés de la investigación crece rápidamente.'),
            ('Still investigational', 'Un panorama de investigación',
             'The evidence is early and still evolving, and the regulatory frameworks are developing too. We give you a candid picture of what is known and what is not.',
             'La evidencia es temprana y está en evolución, y los marcos regulatorios aún se están desarrollando. Le ofrecemos una imagen sincera de lo que se sabe — y lo que no.'),
            ('Physician evaluation first', 'Primero la evaluación médica',
             'Any conversation about exosomes here begins with a careful physician evaluation, and it follows the regulations that apply.',
             'Cualquier discusión relacionada con exosomas en Boston Pain Center comienza con una cuidadosa evaluación médica y sigue las regulaciones aplicables.'),
        ],
        [
            ('Are exosome treatments proven?', '¿Los tratamientos con exosomas están probados?',
             'No. This remains an investigational area. We discuss the current evidence openly so you can make an informed decision.',
             'No — sigue siendo un área de investigación. Discutimos abiertamente el estado actual de la evidencia para que pueda tomar una decisión informada.'),
            ('Is it legal?', '¿Es legal?',
             'The regulations are evolving. We proceed only within applicable law, and only after an individual physician assessment.',
             'Las regulaciones están en evolución. Procedemos solo dentro de la ley aplicable y después de una evaluación médica individualizada.'),
        ],
        notice_kind='exosome')

def build_peptide():
    return service_page('peptide', 'Regenerative Medicine', 'Medicina regenerativa',
        'Peptide therapy', 'Terapia con péptidos',
        'Peptides are short chains of amino acids. They are being studied for roles in recovery and function, and here they are approached case by case, within the rules.',
        'Los péptidos son cadenas cortas de aminoácidos que se estudian por sus roles en la recuperación y la función — abordados aquí con cuidado individualizado y conforme a la normativa.',
        [
            ('What peptides are', 'Qué son los péptidos',
             'Your body makes peptides naturally; they act as signaling molecules. Research is exploring several of them in musculoskeletal and recovery settings.',
             'Los péptidos se encuentran naturalmente en el cuerpo y actúan como moléculas de señalización. La investigación explora varios péptidos en contextos musculoesqueléticos y de recuperación.'),
            ('Case by case', 'Un enfoque individualizado',
             'There is no standard peptide plan that fits everyone. Your physician reviews your history, goals, risks, and alternatives before discussing any option.',
             'No existe un plan de péptidos único para todos. Su médico revisa su historial, objetivos, riesgos y alternativas antes de discutir cualquier opción.'),
            ('The rules, said plainly', 'Cumplimiento y franqueza',
             'Some peptide uses are considered off-label. We explain the regulatory picture, the evidence, and the uncertainties in plain terms.',
             'Algunos usos de péptidos se consideran fuera de indicación. Explicamos claramente el panorama regulatorio, la evidencia y las incertidumbres.'),
        ],
        [
            ('Do I need labs first?', '¿Necesito análisis primero?',
             'Often, yes. Your physician will decide what evaluation is needed before any discussion of a peptide plan.',
             'A menudo, sí. Su médico determinará qué evaluación se necesita antes de cualquier discusión sobre un plan relacionado con péptidos.'),
            ('Are peptides safe?', '¿Son seguros los péptidos?',
             'That depends on the specific peptide, the dose, the source, and your health. Sorting that out is exactly what the consultation is for.',
             'La seguridad depende del péptido específico, la dosis, la fuente y su salud. Para eso es precisamente la consulta médica.'),
        ],
        notice_kind='peptide')

def build_ketamine():
    return service_page('ketamine', 'Ketamine Infusion Center', 'Centro de infusión de ketamina',
        'Ketamine infusion center', 'Centro de infusión de ketamina',
        'Ketamine infusions for selected pain and mood conditions, with screening before and monitoring throughout.',
        'Cuidado de infusión de ketamina evaluado y monitoreado para condiciones seleccionadas de dolor y del estado de ánimo — con protocolos de seguridad en cada paso.',
        [
            ('Screening first', 'Primero la evaluación',
             'It starts with screening, medical and psychiatric, to decide whether infusion therapy is appropriate for you and safe for you. Both questions matter.',
             'La candidatura comienza con una evaluación médica y psiquiátrica exhaustiva para determinar si la terapia de infusión es apropiada y segura para usted.'),
            ('A monitored setting', 'Un entorno monitoreado',
             'Infusions happen in a clinical setting. Your vital signs are monitored and a physician oversees the session from start to finish.',
             'Las infusiones se realizan en un entorno clínico con monitoreo de signos vitales y supervisión médica durante toda la sesión.'),
            ('Who it is discussed for', 'Indicaciones seleccionadas',
             'Ketamine infusion is discussed for certain chronic pain and mood conditions, as an off-label use, usually when earlier approaches have not been enough. It is a decision made carefully, with your physician.',
             'La infusión de ketamina se discute para ciertas condiciones crónicas de dolor y del estado de ánimo, como uso fuera de indicación, cuando los enfoques previos han sido inadecuados — una decisión tomada con cuidado junto a su médico.'),
            ('We keep checking', 'Evaluación continua',
             'We reassess your response over time. The plan gets adjusted, or stopped, based on benefit, side effects, and your goals.',
             'La respuesta se reevalúa en el tiempo, y el plan se ajusta — o se detiene — según el beneficio, los efectos secundarios y sus objetivos.'),
        ],
        [
            ('Is ketamine treatment safe?', '¿Es seguro el tratamiento con ketamina?',
             'With proper screening and monitoring, ketamine infusion has an established safety record in clinical settings. It is not without risks, though, and your physician will review those with you.',
             'Cuando se evalúa y monitorea adecuadamente, la infusión de ketamina tiene un historial de seguridad establecido en entornos clínicos — pero no está exenta de riesgos, que su médico revisará con usted.'),
            ('Will I need multiple sessions?', '¿Necesitaré múltiples sesiones?',
             'Treatment courses vary from person to person. Your physician will propose a plan and reassess it based on your response.',
             'Los cursos de tratamiento varían. Su médico le propondrá un plan y lo reevaluará según su respuesta.'),
            ('Can I drive after?', '¿Puedo conducir después?',
             'No. A responsible adult has to take you home after each session.',
             'No — necesitará que un adulto responsable le lleve a casa después de cada sesión.'),
        ],
        notice_kind='ketamine',
        guides=[('guides/ketamine-preparation-guide.html', 'Ketamine visit preparation guide (printable)', 'Guía de preparación para la visita de ketamina (imprimible)')])

def build_crps():
    return service_page('crps', 'CRPS Center', 'Centro de CRPS',
        'CRPS Center', 'Centro de CRPS',
        'Evaluation and care for complex regional pain syndrome, a condition that is often misunderstood and deserves focused attention.',
        'Evaluación especializada y manejo coordinado para el síndrome de dolor regional complejo — una condición que merece experiencia enfocada.',
        [
            ('Recognizing CRPS', 'Reconociendo el CRPS',
             'CRPS often starts after an injury or surgery, but the pain is far out of proportion to what happened. The limb may change color or temperature, swell, sweat differently, or become hard to move.',
             'El CRPS a menudo sigue a una lesión o cirugía, con un dolor desproporcionado al evento — además de cambios en el color o la temperatura de la piel, hinchazón, sudoración o dificultad de movimiento en la extremidad afectada.'),
            ('How we evaluate', 'Cómo evaluamos',
             'There is no single test for CRPS. Diagnosis is clinical, so we take a careful history, examine you, rule out other causes, and read your prior records and imaging to see the full picture.',
             'El diagnóstico es clínico, apoyado por un historial cuidadoso, examen y exclusión de otras causas. Revisamos registros e imágenes previas para construir el panorama completo.'),
            ('How treatment is organized', 'Manejo coordinado',
             'Treatment may combine interventional options, rehabilitation, careful medication use, and, where it fits, infusion or regenerative evaluation. Plans are built for the individual and reassessed over time.',
             'El cuidado puede combinar opciones intervencionistas, coordinación de rehabilitación, manejo de medicamentos y — cuando corresponda — evaluación de infusión o regenerativa. Los planes son individualizados y se reevalúan en el tiempo.'),
            ('Second opinions welcome', 'Segundas opiniones bienvenidas',
             'CRPS is complex, and a fresh review can help. We offer second opinions for patients, for physicians, and for international cases.',
             'El CRPS es complejo y una revisión nueva puede ayudar. Ofrecemos revisiones estructuradas de segunda opinión para pacientes, médicos y casos internacionales.'),
        ],
        [
            ('Is CRPS curable?', '¿El CRPS tiene cura?',
             'There is no single cure. Early, coordinated care can still improve function and ease pain for many people, and we set goals that are realistic and measurable.',
             'No existe una cura única, pero el cuidado temprano y coordinado puede mejorar la función y reducir el dolor en muchos pacientes. Nos enfocamos en objetivos realistas y medibles.'),
            ('What should I bring?', '¿Qué debo llevar?',
             'Our checklist below covers the records, imaging, medication lists, and symptom notes that make your evaluation more productive.',
             'Nuestra lista de verificación a continuación cubre registros, imágenes, listas de medicamentos y notas de síntomas que hacen su evaluación más productiva.'),
        ],
        guides=[('guides/crps-preparation-checklist.html', 'CRPS preparation checklist (printable)', 'Lista de verificación de preparación para CRPS (imprimible)')])

# ============================ TELEHEALTH / SECOND OPINIONS ============================
def build_telehealth():
    body = page_hero('Telehealth', 'Telesalud',
        'See the physician by video', 'Cuidado desde donde esté',
        'Video visits work well for consultations, follow-ups, and second opinions, when they are clinically appropriate.',
        'Visitas por video seguro para consultas, seguimientos y segundas opiniones — cuando sea clínicamente apropiado.')
    body += f'''
<section><div class="wrap"><div class="two-col"><div>
  <div class="notice notice-info"><h4 data-en="Licensure &amp; location" data-es="Licencia y ubicación">{'Licencia y ubicación' if PAGE_LANG=='es' else 'Licensure &amp; location'}</h4>
  {t('Whether telehealth is available to you depends on where you are, on physician licensure, and on applicable law. We confirm eligibility before scheduling your video visit.',
     'La disponibilidad de telesalud depende de dónde se encuentre usted, la licencia del médico y la ley aplicable. Confirmamos la elegibilidad antes de agendar su visita por video.', 'p')}</div>
  <div class="grid grid-2">
    <div class="card">{t('How it works', 'Cómo funciona', 'h3')}
    {t('1. Request a telehealth consultation using the link below. 2. We confirm you are eligible and send your video link. 3. Meet your physician from home.', '1. Reserve una consulta por telesalud abajo. 2. Confirmamos la elegibilidad y le enviamos su enlace de video seguro. 3. Reúnase con su médico desde su hogar.', 'p')}</div>
    <div class="card">{t('Good fit for', 'Adecuado para', 'h3')}
    {t('New consultations, follow-ups, medication reviews, and second opinions, whenever a physical examination is not required.', 'Nuevas consultas, visitas de seguimiento, revisiones de medicamentos y segundas opiniones — cuando no se requiera un examen físico.', 'p')}</div>
    <div class="card">{t('What you need', 'Lo que necesita', 'h3')}
    {t('A phone, tablet, or computer with a camera, and a quiet, private place to talk. We will walk you through connecting.', 'Un teléfono inteligente, tableta o computadora con cámara, además de un espacio tranquilo y privado. Le guiaremos en la conexión.', 'p')}</div>
    <div class="card">{t('In-person when it matters', 'En persona cuando importa', 'h3')}
    {t('Some evaluations, and every procedure, require you to be here in person. Your physician will tell you which setting your case needs.', 'Algunas evaluaciones y todos los procedimientos requieren una visita en persona. Su médico le indicará el entorno adecuado para su caso.', 'p')}</div>
  </div>
</div><div>
  <div class="card">{t('Book a telehealth visit', 'Reserve una visita por telesalud', 'h3')}
  {t('Request a telehealth consultation. International patients without insurance are welcome to ask.',
     'Solicite una consulta por telesalud — disponible para pacientes internacionales sin seguro.', 'p')}
  <a class="btn btn-gold" href="booking.html" data-en="Request a Consultation" data-es="Solicitar una consulta">{'Solicitar una consulta' if PAGE_LANG=='es' else 'Request a Consultation'}</a></div>
</div></div></div></section>
'''
    return page('Telehealth | Boston Pain Center', 'Telesalud | Boston Pain Center', 'telehealth', body,
                desc_en='Telehealth at Boston Pain Center: who is eligible, how a video visit works, and how to request one.',
                desc_es='Visitas por video seguro — elegibilidad, proceso y reserva.')

def build_second():
    body = page_hero('Second Opinions', 'Segundas opiniones',
        'A second set of eyes', 'Una revisión independiente en la que puede confiar',
        'A documented review of your diagnosis and options, for patients, for physicians, and for international cases.',
        'Para pacientes, médicos y casos internacionales — una revisión estructurada y documentada de su diagnóstico y opciones.')
    body += f'''
<section><div class="wrap"><div class="grid grid-3">
  <div class="card">{t('For patients', 'Para pacientes', 'h3')}
  {t('Maybe the diagnosis is unclear. Maybe two doctors have told you different things. We review your records and imaging and give you a clear written assessment, with options.',
     '¿Diagnóstico poco claro? ¿Recomendaciones contradictorias? Revisamos sus registros e imágenes y le damos una evaluación clara y escrita con opciones.', 'p')}</div>
  <div class="card">{t('For physicians', 'Para médicos', 'h3')}
  {t('Send us the complex or refractory case. You will get an independent interventional or regenerative perspective, and a timely, collegial reply.',
     'Refiera casos complejos o refractarios para una perspectiva intervencionista o regenerativa independiente — con comunicación oportuna y colegiada de vuelta a usted.', 'p')}</div>
  <div class="card">{t('International', 'Internacional', 'h3')}
  {t('If you live abroad, we can review your records remotely and meet by video, and advise you honestly on whether traveling for care is worth it.',
     'Revisión remota de registros y consulta por video para pacientes en el extranjero, con orientación sobre si viajar para recibir cuidado está justificado.', 'p')}</div>
</div>
<div class="card" style="margin-top:26px"><div class="two-col"><div>
  {t('How a second opinion works', 'Cómo funciona una segunda opinión', 'h3')}
  {t('1. Request a second-opinion review. 2. We will tell you how to share your records and imaging securely. Please do not send them until we do. 3. You receive a written assessment with recommendations, by video or in person.',
     '1. Solicite una revisión de segunda opinión. 2. Comparta sus registros e imágenes a través de nuestro proceso seguro. 3. Reciba una evaluación documentada con recomendaciones — por video o en persona.', 'p')}
  {t('If you are an international patient without insurance, consultations and second opinions are self-pay. We confirm the fee with you before your review begins.',
     'Para pacientes internacionales sin seguro, las consultas y segundas opiniones se ofrecen con pago directo. Los honorarios se confirman con usted antes de comenzar su revisión.', 'p')}
</div><div style="align-self:center">
  <a class="btn btn-gold" href="booking.html" data-en="Request a Second Opinion" data-es="Solicitar una segunda opinión">{'Solicitar una segunda opinión' if PAGE_LANG=='es' else 'Request a Second Opinion'}</a>
  <div style="margin-top:.8rem"><a href="professional-portal.html" data-en="Physicians: use the Professional Portal →" data-es="Médicos: use el Portal profesional →">{'Médicos: use el Portal profesional →' if PAGE_LANG=='es' else 'Physicians: use the Professional Portal →'}</a></div>
</div></div></div>
</div></section>
'''
    return page('Second Opinions | Boston Pain Center', 'Segundas opiniones | Boston Pain Center', 'second', body,
                desc_en='Independent second opinions at Boston Pain Center, for patients, physicians, and international cases.',
                desc_es='Revisiones independientes de segunda opinión para pacientes, médicos y casos internacionales.')

# ============================ PORTALS ============================
def build_professional():
    global PAGE_LANG
    body = page_hero('Professional Portal', 'Portal profesional',
        'For referring professionals', 'Una línea directa para profesionales',
        'Physicians, attorneys, employers, insurers, case managers, facilities, and international partners can reach the clinic here.',
        'Para médicos, abogados, empleadores, aseguradoras, gestores de casos, instituciones y socios internacionales.')
    body += f'''
<section><div class="wrap"><div class="two-col"><div>
  <div class="notice notice-demo"><h4 data-en="Demonstration intake" data-es="Recepción de demostración">Demonstration intake</h4>
  <p style="margin:.3rem 0 0" data-en="This is a demonstration only. Submissions are not yet transmitted to a secure system, so please do not include any patient-identifiable information." data-es="Esta es una demostración. Las solicitudes aún no se transmiten a un sistema seguro. No incluya información identificable de pacientes.">This is a demonstration only. Submissions are not yet transmitted to a secure system, so please do not include any patient-identifiable information.</p></div>
  <div class="form-card"><form class="bpc-form" data-ref-prefix="BPC-PRO" novalidate>
    <div class="field"><label for="pf-org" data-en="Organization type *" data-es="Tipo de organización *">Organization type *</label>
      <select id="pf-org" data-required><option value="" data-en="Select…" data-es="Seleccione…">Select…</option>
      <option data-en="Physician / Practice" data-es="Médico / Consultorio">Physician / Practice</option><option data-en="Attorney / Law Firm" data-es="Abogado / Bufete">Attorney / Law Firm</option><option data-en="Employer" data-es="Empleador">Employer</option>
      <option data-en="Insurer / Payer" data-es="Aseguradora / Pagador">Insurer / Payer</option><option data-en="Case Manager" data-es="Gestor de casos">Case Manager</option><option data-en="Hospital / Rehab Facility" data-es="Hospital / Centro de rehabilitación">Hospital / Rehab Facility</option>
      <option data-en="International Healthcare Partner" data-es="Socio internacional de salud">International Healthcare Partner</option><option data-en="Media / Sponsorship" data-es="Medios / Patrocinio">Media / Sponsorship</option><option data-en="Other" data-es="Otro">Other</option></select>
      <span class="err" data-en="Please choose an organization type." data-es="Elija un tipo de organización.">Please choose an organization type.</span></div>
    <div class="grid grid-2">
      <div class="field"><label for="pf-name" data-en="Full name *" data-es="Nombre completo *">Full name *</label><input id="pf-name" data-required autocomplete="name"><span class="err" data-en="Required." data-es="Requerido.">Required.</span></div>
      <div class="field"><label for="pf-title" data-en="Title / Role" data-es="Cargo / Función">Title / Role</label><input id="pf-title" autocomplete="organization-title"></div>
    </div>
    <div class="grid grid-2">
      <div class="field"><label for="pf-email" data-en="Work email *" data-es="Correo laboral *">Work email *</label><input id="pf-email" type="email" data-required autocomplete="email"><span class="err" data-en="Enter a valid email." data-es="Ingrese un correo válido.">Enter a valid email.</span></div>
      <div class="field"><label for="pf-phone" data-en="Phone *" data-es="Teléfono *">Phone *</label><input id="pf-phone" data-required data-validate="phone" autocomplete="tel"><span class="err" data-en="Enter a valid phone." data-es="Ingrese un teléfono válido.">Enter a valid phone.</span></div>
    </div>
    <div class="field"><label for="pf-orgname" data-en="Organization name *" data-es="Nombre de la organización *">Organization name *</label><input id="pf-orgname" data-required autocomplete="organization"><span class="err" data-en="Required." data-es="Requerido.">Required.</span></div>
    <div class="field"><label for="pf-req" data-en="Describe your request *" data-es="Describa su solicitud *">Describe your request *</label><textarea id="pf-req" rows="5" data-required></textarea><span class="err" data-en="Required — do not include patient names or identifiers." data-es="Requerido — no incluya nombres ni identificadores de pacientes.">Required — do not include patient names or identifiers.</span></div>
    <div class="field"><label class="checkrow"><input type="checkbox" data-required><span data-en="I understand this demonstration form is not a secure medical-record system, and I will not submit patient-identifiable information here." data-es="Entiendo que este formulario de demostración no es un sistema seguro de registros médicos y no enviaré información identificable de pacientes aquí.">I understand this demonstration form is not a secure medical-record system, and I will not submit patient-identifiable information here.</span></label><span class="err" data-en="Please acknowledge to continue." data-es="Por favor confirme para continuar.">Please acknowledge to continue.</span></div>
    <button class="btn btn-navy" type="submit" data-en="Submit Request" data-es="Enviar solicitud">Submit Request</button>
  </form>
  <div class="form-confirm"><h3 data-en="Demonstration only — request NOT sent" data-es="Solo demostración — solicitud NO enviada">Demonstration only — request NOT sent</h3>
    <p data-en="This form did not transmit your request, and no follow-up will come from it. Your demonstration reference number:" data-es="Este formulario no transmitió su solicitud y no habrá seguimiento a partir de él. Su número de referencia de demostración:">This form did not transmit your request, and no follow-up will come from it. Your demonstration reference number:</p>
    <div class="ref-number">BPC-PRO-…</div>
    <p class="kbd-hint" data-en="Demonstration reference only — not a clinic record." data-es="Solo referencia de demostración — no es un registro de la clínica.">Demonstration reference only — not a clinic record.</p></div></div>
</div><div>
  <div class="card"><h3 data-en="Who uses this portal" data-es="Quién usa este portal">Who uses this portal</h3>
  <p data-en="Referring physicians · Attorneys & law firms · Employers · Insurers · Case managers · Hospitals & rehab facilities · International partners · Media & sponsors" data-es="Médicos remitentes · Abogados y bufetes · Empleadores · Aseguradoras · Gestores de casos · Hospitales y centros de rehabilitación · Socios internacionales · Medios y patrocinadores">Referring physicians · Attorneys &amp; law firms · Employers · Insurers · Case managers · Hospitals &amp; rehab facilities · International partners · Media &amp; sponsors</p></div>
  <div class="card" style="margin-top:18px"><h3 data-en="Prefer to talk?" data-es="¿Prefiere hablar?">Prefer to talk?</h3>
  <p><span data-en="Call " data-es="Llame al ">Call </span><a href="tel:+16173612166">{PHONE_DISPLAY}</a></p></div>
</div></div></div></section>
'''
    return page('Professional Portal | Boston Pain Center', 'Portal profesional | Boston Pain Center', 'pro', body,
                default_lang='es',
                desc_en='Professional inquiries to Boston Pain Center, from physicians, attorneys, employers, insurers, and partners.',
                desc_es='Recepción profesional para médicos, abogados, empleadores, aseguradoras y socios.')

def build_patient_portal():
    body = page_hero('Patient Portal', 'Portal del paciente',
        'Patient portal — demonstration', 'Portal del paciente — demostración',
        'Explore a preview of the future patient portal. Nothing here is connected to real records.',
        'Explore una vista previa del futuro portal del paciente. Nada aquí está conectado a registros reales.')
    body += f'''
<section><div class="wrap" style="max-width:760px">
  <div class="notice notice-demo"><h4 data-en="Demonstration only" data-es="Solo demostración">{'Solo demostración' if PAGE_LANG=='es' else 'Demonstration only'}</h4>
  {t('This is only a preview — it is not connected to anything real. Please do not enter real personal or medical information.',
     'Esta es una vista previa no productiva. No ingrese información personal o médica real.', 'p')}</div>
  <div id="demoLoginWrap" class="form-card">
    <form id="demoLoginForm" novalidate>
      {t('Demo sign-in', 'Inicio de sesión de demostración', 'h3')}
      <div class="field"><label data-en="Email" data-es="Correo electrónico">{'Correo electrónico' if PAGE_LANG=='es' else 'Email'}</label><input type="email" {tph('you@example.com', 'usted@ejemplo.com')}></div>
      <div class="field"><label data-en="Password" data-es="Contraseña">{'Contraseña' if PAGE_LANG=='es' else 'Password'}</label><span class="pw-wrap"><input id="demoPassword" type="password" {tph('Demo password', 'Contraseña de demostración')}><button type="button" class="pw-eye" data-eye-for="demoPassword" data-show="Show" data-hide="Hide" aria-pressed="false" aria-label="Show password">Show</button></span></div>
      <button class="btn btn-teal" type="submit" data-en="Enter Demo" data-es="Entrar a la demostración">{'Entrar a la demostración' if PAGE_LANG=='es' else 'Enter Demo'}</button>
      <p class="kbd-hint" style="margin-top:.8rem" data-en="Any email and password will work — this is only a demo." data-es="Cualquier correo y contraseña entrará a la demostración.">{'Cualquier correo y contraseña entrará a la demostración.' if PAGE_LANG=='es' else 'Any email and password will work — this is only a demo.'}</p>
      <p><button type="button" class="link-button" id="demoForgot" aria-expanded="false" aria-controls="demoForgotPanel" data-en="Forgot password?" data-es="¿Olvidó su contraseña?">{'¿Olvidó su contraseña?' if PAGE_LANG=='es' else 'Forgot password?'}</button></p>
      <div id="demoForgotPanel" hidden><p data-en="This is a demonstration — there is no real account or password to reset. Any email and password enter the demo. For real care, contact the clinic." data-es="Esto es una demostración: no hay una cuenta ni contraseña real que restablecer. Cualquier correo y contraseña entran a la demostración. Para atención real, contacte a la clínica.">{'Esto es una demostración: no hay una cuenta ni contraseña real que restablecer. Cualquier correo y contraseña entran a la demostración. Para atención real, contacte a la clínica.' if PAGE_LANG=='es' else 'This is a demonstration — there is no real account or password to reset. Any email and password enter the demo. For real care, contact the clinic.'}</p><p><a class="btn btn-ghost btn-sm" href="contact.html" data-en="Contact the clinic" data-es="Contactar a la clínica">{'Contactar a la clínica' if PAGE_LANG=='es' else 'Contact the clinic'}</a></p></div>
      <script>document.getElementById('demoForgot').addEventListener('click',function(){{var p=document.getElementById('demoForgotPanel');p.hidden=!p.hidden;this.setAttribute('aria-expanded',p.hidden?'false':'true');}});</script>
    </form>
  </div>
  <div id="demoDash" style="display:none">
    <div class="card">
      {t('Welcome to your portal preview', 'Bienvenido a la vista previa de su portal', 'h3')}
      <p><span class="verify-note" data-en="Sample data — demonstration only" data-es="Datos de muestra — solo demostración">{'Datos de muestra — solo demostración' if PAGE_LANG=='es' else 'Sample data — demonstration only'}</span></p>
      <div class="grid grid-2" style="margin-top:1rem">
        <div><strong data-en="Next visit (sample)" data-es="Próxima visita (muestra)">{'Próxima visita (muestra)' if PAGE_LANG=='es' else 'Next visit (sample)'}</strong><p data-en="Tue, Oct 6 · 10:30 AM — Follow-up" data-es="Mar, 6 oct · 10:30 AM — Seguimiento">{'Mar, 6 oct · 10:30 AM — Seguimiento' if PAGE_LANG=='es' else 'Tue, Oct 6 · 10:30 AM — Follow-up'}</p></div>
        <div><strong data-en="Messages (sample)" data-es="Mensajes (muestra)">{'Mensajes (muestra)' if PAGE_LANG=='es' else 'Messages (sample)'}</strong><p data-en="1 unread from your care team" data-es="1 sin leer de su equipo de cuidado">{'1 sin leer de su equipo de cuidado' if PAGE_LANG=='es' else '1 unread from your care team'}</p></div>
        <div><strong data-en="Prescriptions (sample)" data-es="Recetas (muestra)">{'Recetas (muestra)' if PAGE_LANG=='es' else 'Prescriptions (sample)'}</strong><p data-en="2 active" data-es="2 activas">{'2 activas' if PAGE_LANG=='es' else '2 active'}</p></div>
        <div><strong data-en="Documents (sample)" data-es="Documentos (muestra)">{'Documentos (muestra)' if PAGE_LANG=='es' else 'Documents (sample)'}</strong><p data-en="After-visit summary available" data-es="Resumen de visita disponible">{'Resumen de visita disponible' if PAGE_LANG=='es' else 'After-visit summary available'}</p></div>
      </div>
    </div>
  </div>
</div></section>
'''
    return page('Patient Portal Demo | Boston Pain Center', 'Demostración del portal | Boston Pain Center', 'patient-portal', body,
                desc_en='Demonstration preview of the future Boston Pain Center patient portal.',
                desc_es='Vista previa de demostración del futuro portal del paciente de Boston Pain Center.')

# ============================ PODCAST / VIDEO TIPS ============================
def build_podcast():
    body = page_hero('Dr. Feliz Podcast', 'Podcast del Dr. Feliz',
        'Pain and recovery, talked through weekly', 'Una conversación semanal sobre dolor y recuperación',
        'Each week Dr. Roberto Feliz talks through pain, regenerative medicine, and recovery in plain language. A new episode comes out every week.',
        'El Dr. Roberto Feliz explica el dolor, la medicina regenerativa y la recuperación en lenguaje claro — nuevo episodio cada semana.')
    body += f'''
<section><div class="wrap">
  <div id="podcastFeatured" style="margin-bottom:26px"></div>
  <div class="two-col"><div>
    {t('Episode archive', 'Archivo de episodios', 'h2')}
    <input id="podcastSearch" {tph('Search episodes…', 'Buscar episodios…')} style="width:100%;padding:12px 14px;border:1.5px solid var(--line);border-radius:10px;margin:.6rem 0" aria-label="Search">
    <div id="podcastFilters" class="filter-bar"></div>
    <div id="podcastList" class="grid" style="grid-template-columns:1fr"></div>
    <div id="podcastEmpty" class="empty-state" style="display:none"><div class="big">🎙️</div>
      {t('New episodes every week.', 'Nuevos episodios cada semana — vuelva pronto.', 'h3')}
      {t('Leave your email below and we will let you know when the next episode is out.', 'Suscríbase abajo y le avisaremos cuando salga el próximo episodio.', 'p')}</div>
  </div><div>
    <div class="card">{t('Get told when a new one lands', 'No se pierda ningún episodio', 'h3')}
    {t('A short email, once a week, when the new episode is published.', 'Reciba un correo breve cuando se publique un nuevo episodio semanal.', 'p')}
    <form class="bpc-form" data-ref-prefix="BPC-NEWS" novalidate>
      <div class="field"><label data-en="Email *" data-es="Correo electrónico *">{'Correo electrónico *' if PAGE_LANG=='es' else 'Email *'}</label>
      <input type="email" data-required {tph('you@example.com', 'usted@ejemplo.com')}><span class="err" data-en="Enter a valid email." data-es="Ingrese un correo válido.">{'Ingrese un correo válido.' if PAGE_LANG=='es' else 'Enter a valid email.'}</span></div>
      <button class="btn btn-teal btn-sm" type="submit" data-en="Subscribe" data-es="Suscribirse">{'Suscribirse' if PAGE_LANG=='es' else 'Subscribe'}</button>
    </form>
    <div class="form-confirm">{t('Demonstration only — NOT subscribed', 'Solo demostración — NO suscrito', 'h3')}
      {t('This form did not subscribe you to anything. Your demonstration reference:', 'Este formulario no lo suscribió a nada. Su referencia de demostración:', 'p')}<div class="ref-number">BPC-NEWS-…</div></div></div>
    <div class="card" style="margin-top:18px">{t('', 'Próximamente', 'h3')}
    {t('',
       'Las integraciones con Spotify, Apple Podcasts y YouTube están en camino.', 'p')}</div>
  </div></div>
</div></section>
'''
    return page('Dr. Feliz Podcast | Boston Pain Center', 'Podcast del Dr. Feliz | Boston Pain Center', 'podcast', body,
                desc_en='The Dr. Feliz Podcast: a weekly conversation with Dr. Roberto Feliz on pain and recovery.',
                desc_es='Podcast semanal con el Dr. Roberto Feliz sobre dolor, recuperación y medicina regenerativa.')

def build_tips():
    body = page_hero('Daily Video Tips', 'Consejos diarios en video',
        'One short tip a day', 'Un consejo breve, cada día',
        'Every day, Dr. Roberto Feliz shares a short, practical video tip about movement, recovery, or living better with pain.',
        'El Dr. Roberto Feliz comparte un consejo breve y práctico en video cada día — movimiento, recuperación y vivir mejor con dolor.')
    body += f'''
<section><div class="wrap">
  <div id="tipsFeatured" style="margin-bottom:26px"></div>
  {t('Tip archive', 'Archivo de consejos', 'h2')}
  <input id="tipsSearch" {tph('Search tips…', 'Buscar consejos…')} style="width:100%;max-width:480px;padding:12px 14px;border:1.5px solid var(--line);border-radius:10px;margin:.6rem 0" aria-label="Search">
  <div id="tipsFilters" class="filter-bar"></div>
  <div id="tipsList" class="grid grid-2"></div>
  <div id="tipsEmpty" class="empty-state" style="display:none"><div class="big">▶</div>
    {t('', 'Nuevos consejos cada día — vuelva pronto.', 'h3')}
    {t('Dr. Roberto Feliz posts a short video tip every day.', 'El Dr. Roberto Feliz publica un consejo breve en video cada día.', 'p')}</div>
  <div class="notice notice-info" style="margin-top:26px"><h4 data-en="Educational only" data-es="Solo educativo">{'Solo educativo' if PAGE_LANG=='es' else 'Educational only'}</h4>
  {t('These tips are general education, not medical advice for your situation. Always talk to your own physician about your care.',
     'Los consejos en video son educación general, no consejo médico para su situación. Siempre consulte a su médico sobre su propio cuidado.', 'p')}</div>
</div></section>
'''
    return page('Daily Video Tips | Boston Pain Center', 'Consejos diarios | Boston Pain Center', 'tips', body,
                desc_en='Short daily video tips from Dr. Roberto Feliz on movement, recovery, and living with pain.',
                desc_es='Consejos breves diarios en video con el Dr. Roberto Feliz.')

# ============================ RESOURCES / BOOKING / CONTACT / PRIVACY ============================
def build_resources():
    guides = [
        ('guides/crps-preparation-checklist.html', '📋', 'CRPS preparation checklist', 'Lista de verificación de preparación para CRPS',
         'What to bring to a CRPS evaluation: records, imaging, medications, and notes on your symptoms.', 'Registros, imágenes, medicamentos y notas de síntomas para llevar.'),
        ('guides/prp-preparation-guide.html', '💉', 'PRP preparation guide', 'Guía de preparación para PRP',
         'How to get ready for a PRP visit, and what to do after it.', 'Antes y después de su visita de PRP.'),
        ('guides/ketamine-preparation-guide.html', '💧', 'Ketamine visit preparation guide', 'Guía de preparación para la visita de ketamina',
         'Screening, what infusion day is like, and how to look after yourself afterward.', 'Evaluación, qué esperar y cuidados posteriores.'),
    ]
    gc = '\n'.join(f'''<div class="card"><div class="icon-badge">{icon}</div>
      <h3 data-en="{esc(en)}" data-es="{esc(es)}">{esc(es if PAGE_LANG=='es' else en)}</h3>
      <p data-en="{esc(den)}" data-es="{esc(des)}">{esc(des if PAGE_LANG=='es' else den)}</p>
      <a class="btn btn-outline btn-sm" href="{h}" data-en="View &amp; Print" data-es="Ver e imprimir">{'Ver e imprimir' if PAGE_LANG=='es' else 'View &amp; Print'}</a></div>'''
      for h, icon, en, es, den, des in guides)
    body = page_hero('Patient Resources', 'Recursos para pacientes',
        'Come prepared', 'Prepárese con confianza',
        'Checklists and preparation guides, so you get the most out of each visit.',
        'Listas de verificación, guías de preparación y educación para aprovechar cada visita.')
    body += f'''
<section><div class="wrap">
  {t('Downloadable guides', 'Guías descargables', 'h2')}<div class="gold-rule"></div>
  <div class="grid grid-3">{gc}</div>
  <div id="moreResources" style="margin-top:26px" hidden>
    {t('More resources', 'Más recursos', 'h2')}<div class="gold-rule"></div>
    <div class="grid grid-3" id="moreResourcesGrid"></div>
  </div>
  <div class="grid grid-2" style="margin-top:26px">
    <div class="card">{t('Your first visit', 'Su primera visita', 'h3')}
    {t('Bring your prior imaging and procedure reports, a full medication list, and notes on what has helped your pain and what has not.',
       'Traiga imágenes previas, informes de procedimientos, una lista completa de medicamentos y notas sobre lo que ha ayudado — y lo que no — a su dolor.', 'p')}</div>
    <div class="card">{t('Questions to ask', 'Preguntas para hacer', 'h3')}
    {t('What is the diagnosis? What are my options with benefits and risks? What happens if I do nothing? What is the realistic timeline?',
       '¿Cuál es el diagnóstico? ¿Cuáles son mis opciones con beneficios y riesgos? ¿Qué pasa si no hago nada? ¿Cuál es el plazo realista?', 'p')}</div>
  </div>
</div></section>
'''
    body += '''
<script>
/* "More resources" — files uploaded as "Other" in the back office. */
(function () {
  var wrap = document.getElementById('moreResources');
  var grid = document.getElementById('moreResourcesGrid');
  if (!wrap || !grid) return;
  function esc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
  function langNow(){return document.documentElement.getAttribute('lang')==='en'?'en':'es';}
  function pick(o){var l=langNow();return (o&&(o[l]||o.en||o.es))||'';}
  function iconFor(url){
    if (/\.pdf(\?|$)/i.test(url)) return '📄';
    if (/\.(png|jpe?g|webp|gif)(\?|$)/i.test(url)) return '🖼️';
    return '📎';
  }
  function fileLabel(url){
    var m = url.split('?')[0].split('/').pop() || '';
    return m.replace(/^[0-9a-f-]{36}-/i, '');
  }
  function render(data){
    var items = (data.items || []);
    if (!items.length) return;
    wrap.hidden = false;
    grid.innerHTML = items.map(function (i) {
      var isImg = /\.(png|jpe?g|webp|gif)(\?|$)/i.test(i.fileUrl || '');
      var preview = isImg
        ? '<a href="' + esc(i.fileUrl) + '" target="_blank" rel="noopener"><img src="' + esc(i.fileUrl) + '" alt="" style="width:100%;border-radius:10px;margin-bottom:.6rem" loading="lazy"></a>'
        : '<div class="icon-badge">' + iconFor(i.fileUrl || '') + '</div>';
      return '<div class="card">' + preview +
        '<h3>' + esc(pick(i.title)) + '</h3>' +
        (pick(i.description) ? '<p>' + esc(pick(i.description)) + '</p>' : '') +
        '<p style="font-size:.85rem;color:var(--muted)">' + esc(i.date || '') + '</p>' +
        '<a class="btn btn-outline btn-sm" href="' + esc(i.fileUrl) + '" target="_blank" rel="noopener" download>' +
        '<span data-en="Download" data-es="Descargar">Descargar</span>' +
        (fileLabel(i.fileUrl) ? ' · ' + esc(fileLabel(i.fileUrl)) : '') + '</a></div>';
    }).join('');
  }
  function load(){
    fetch('/api/bpc-media-public?type=other')
      .then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(render)
      .catch(function () {});
  }
  load();
  document.addEventListener('bpc-lang', load);
})();
</script>
'''
    return page('Patient Resources | Boston Pain Center', 'Recursos para pacientes | Boston Pain Center', 'resources', body,
                desc_en='Printable checklists and preparation guides for Boston Pain Center patients.',
                desc_es='Listas de verificación y guías descargables.')

def build_booking():
    body = page_hero('Request a Consultation', 'Solicitar una consulta',
        'Request your consultation', 'Solicite su consulta',
        'Consultations and second opinions for local and international patients, including people without insurance. Please note: this form is a demonstration. Nothing you enter here is sent to the clinic.',
        'Consultas y segundas opiniones para pacientes locales e internacionales — incluyendo quienes no tienen seguro. Este es un formulario de demostración: nada de lo que ingrese aquí se envía a la clínica.')
    body += f'''
<section><div class="wrap" id="bookingApp">
  <div class="steps" id="bookSteps">
    <div class="step" data-en="1. Choose service" data-es="1. Elija el servicio">{'1. Elija el servicio' if PAGE_LANG=='es' else '1. Choose service'}</div>
    <div class="step" data-en="2. Your details" data-es="2. Sus datos">{'2. Sus datos' if PAGE_LANG=='es' else '2. Your details'}</div>
    <div class="step" data-en="3. Demo complete" data-es="3. Demostración completada">{'3. Demostración completada' if PAGE_LANG=='es' else '3. Demo complete'}</div>
  </div>
  <div class="notice notice-demo"><h4 data-en="Demonstration request" data-es="Solicitud de demostración">{'Solicitud de demostración' if PAGE_LANG=='es' else 'Demonstration request'}</h4>
  {t('This form is a demonstration for now, until a secure, HIPAA-compliant system is connected. Please do not enter sensitive medical details.',
     'Este formulario de solicitud es una demostración hasta que se conecte un sistema compatible con HIPAA. Por favor no ingrese detalles médicos sensibles.', 'p')}</div>
  <div id="svcGrid" class="service-pick"></div>
  <div id="bookStep2" style="display:none"><div class="form-card">
    <h3><span data-en="Request:" data-es="Solicitud:">{'Solicitud:' if PAGE_LANG=='es' else 'Request:'}</span> <span id="chosenSvcName"></span></h3>
    <form id="bookingForm" novalidate>
      <div class="grid grid-2">
        <div class="field"><label data-en="Full name *" data-es="Nombre completo *">{'Nombre completo *' if PAGE_LANG=='es' else 'Full name *'}</label><input data-required autocomplete="name"><span class="err" data-en="Required." data-es="Requerido.">{'Requerido.' if PAGE_LANG=='es' else 'Required.'}</span></div>
        <div class="field"><label data-en="Email *" data-es="Correo electrónico *">{'Correo electrónico *' if PAGE_LANG=='es' else 'Email *'}</label><input type="email" data-required autocomplete="email"><span class="err" data-en="Enter a valid email." data-es="Ingrese un correo válido.">{'Ingrese un correo válido.' if PAGE_LANG=='es' else 'Enter a valid email.'}</span></div>
      </div>
      <div class="grid grid-2">
        <div class="field"><label data-en="Phone *" data-es="Teléfono *">{'Teléfono *' if PAGE_LANG=='es' else 'Phone *'}</label><input data-required data-validate="phone" autocomplete="tel"><span class="err" data-en="Enter a valid phone." data-es="Ingrese un teléfono válido.">{'Ingrese un teléfono válido.' if PAGE_LANG=='es' else 'Enter a valid phone.'}</span></div>
        <div class="field"><label data-en="Preferred date" data-es="Fecha preferida">{'Fecha preferida' if PAGE_LANG=='es' else 'Preferred date'}</label><input type="date"></div>
      </div>
      <div class="field"><label data-en="Visit type" data-es="Tipo de visita">{'Tipo de visita' if PAGE_LANG=='es' else 'Visit type'}</label>
        <select><option data-en="In person" data-es="En persona">{'En persona' if PAGE_LANG=='es' else 'In person'}</option><option data-en="Telehealth (where eligible)" data-es="Telesalud (donde sea elegible)">{'Telesalud (donde sea elegible)' if PAGE_LANG=='es' else 'Telehealth (where eligible)'}</option></select></div>
      <div class="field"><label data-en="Brief reason for visit" data-es="Motivo breve de la visita">{'Motivo breve de la visita' if PAGE_LANG=='es' else 'Brief reason for visit'}</label><textarea rows="3" {tph('e.g. lower back pain for 6 months', 'ej. dolor lumbar desde hace 6 meses')}></textarea></div>
      <div class="field"><label class="checkrow"><input type="checkbox" data-required><span data-en="I understand this is a demonstration request and not a secure medical record." data-es="Entiendo que esta es una solicitud de demostración y no un registro médico seguro.">{'Entiendo que esta es una solicitud de demostración y no un registro médico seguro.' if PAGE_LANG=='es' else 'I understand this is a demonstration request and not a secure medical record.'}</span></label><span class="err" data-en="Please acknowledge to continue." data-es="Por favor confirme para continuar.">{'Por favor confirme para continuar.' if PAGE_LANG=='es' else 'Please acknowledge to continue.'}</span></div>
      <button class="btn btn-gold" type="submit" data-en="Send Request" data-es="Enviar solicitud">{'Enviar solicitud' if PAGE_LANG=='es' else 'Send Request'}</button>
    </form>
  </div></div>
  <div id="bookStep3" style="display:none"><div class="form-card" style="text-align:center">
    {t('Demonstration complete — nothing was sent', 'Demostración completada — no se envió nada', 'h2')}
    {t('Service:', 'Servicio:', 'p')}<p><strong id="bookSvcEcho"></strong></p>
    {t('Your request reference:', 'Su referencia de solicitud:', 'p')}<div class="ref-number" id="bookRef">BPC-BOOK-…</div>
    {t('If you are an international patient without insurance, consultations and second opinions are self-pay. The clinic will confirm the fees when online intake opens.',
       'Para pacientes internacionales sin seguro, las consultas y segundas opiniones se ofrecen con pago directo. Los honorarios serán confirmados por la clínica cuando se abra la recepción en vivo.', 'p')}
    <p class="kbd-hint" style="margin-top:1.2rem" data-en="This demonstration did not send your request and did not book an appointment." data-es="Esta demostración no envió su solicitud ni reservó una cita.">{'Esta demostración no envió su solicitud ni reservó una cita.' if PAGE_LANG=='es' else 'This demonstration did not send your request and did not book an appointment.'}</p>
  </div></div>
</div></section>
'''
    return page('Request a Consultation | Boston Pain Center', 'Solicitar una consulta | Boston Pain Center', 'booking', body,
                desc_en='Request a consultation or a second opinion. Local and international patients, including people without insurance.',
                desc_es='Solicite una consulta o segunda opinión — para pacientes locales e internacionales, incluyendo quienes no tienen seguro.')

def build_contact():
    body = page_hero('Contact', 'Contacto',
        'Talk to us', 'Estamos aquí para ayudarle',
        'Call, write, or send an inquiry. English or Spanish, whichever you prefer.',
        'Llámenos, escríbanos o envíe una consulta — en inglés o español.')
    body += f'''
<section><div class="wrap"><div class="two-col"><div>
  <div class="grid grid-2">
    <div class="card">{t('Call us', 'Llámenos', 'h3')}<p><a href="tel:+16173612166" style="font-size:1.2rem;font-weight:700">{PHONE_DISPLAY}</a></p>{t('We answer in English and Spanish.', 'Llámenos — estamos para ayudarle.', 'p', 'kbd-hint')}</div>
    <div class="card">{t('Visit us', 'Visítenos', 'h3')}{t('188 Providence St, Hyde Park, MA 02136', '188 Providence St, Hyde Park, MA 02136', 'p')}</div>
  </div>
  <div class="notice notice-emergency" style="margin-top:22px"><h4 data-en="In an emergency" data-es="En una emergencia">{'En una emergencia' if PAGE_LANG=='es' else 'In an emergency'}</h4>
  {t('Call 911, or go to your nearest emergency room. Please do not use this form for urgent medical needs.',
     'Llame al 911 o acuda al departamento de emergencias más cercano. No use este formulario para necesidades médicas urgentes.', 'p')}</div>
  <div class="form-card" style="margin-top:22px"><form class="bpc-form" data-ref-prefix="BPC" novalidate>
    {t('Send an inquiry', 'Envíe una consulta', 'h3')}
    <div class="grid grid-2">
      <div class="field"><label data-en="Full name *" data-es="Nombre completo *">{'Nombre completo *' if PAGE_LANG=='es' else 'Full name *'}</label><input data-required autocomplete="name"><span class="err" data-en="Required." data-es="Requerido.">{'Requerido.' if PAGE_LANG=='es' else 'Required.'}</span></div>
      <div class="field"><label data-en="Email *" data-es="Correo electrónico *">{'Correo electrónico *' if PAGE_LANG=='es' else 'Email *'}</label><input type="email" data-required autocomplete="email"><span class="err" data-en="Enter a valid email." data-es="Ingrese un correo válido.">{'Ingrese un correo válido.' if PAGE_LANG=='es' else 'Enter a valid email.'}</span></div>
    </div>
    <div class="field"><label data-en="Phone" data-es="Teléfono">{'Teléfono' if PAGE_LANG=='es' else 'Phone'}</label><input data-validate="phone" autocomplete="tel"><span class="err" data-en="Enter a valid phone." data-es="Ingrese un teléfono válido.">{'Ingrese un teléfono válido.' if PAGE_LANG=='es' else 'Enter a valid phone.'}</span></div>
    <div class="field"><label data-en="Topic *" data-es="Tema *">{'Tema *' if PAGE_LANG=='es' else 'Topic *'}</label>
      <select data-required><option value="">—</option>
      <option data-en="New appointment" data-es="Nueva cita">{'Nueva cita' if PAGE_LANG=='es' else 'New appointment'}</option>
      <option data-en="Telehealth" data-es="Telesalud">{'Telesalud' if PAGE_LANG=='es' else 'Telehealth'}</option>
      <option data-en="Second opinion" data-es="Segunda opinión">{'Segunda opinión' if PAGE_LANG=='es' else 'Second opinion'}</option>
      <option data-en="Other" data-es="Otro">{'Otro' if PAGE_LANG=='es' else 'Other'}</option></select>
      <span class="err" data-en="Please choose a topic." data-es="Elija un tema.">{'Elija un tema.' if PAGE_LANG=='es' else 'Please choose a topic.'}</span></div>
    <div class="field"><label data-en="Message *" data-es="Mensaje *">{'Mensaje *' if PAGE_LANG=='es' else 'Message *'}</label><textarea rows="5" data-required {tph('How can we help?', '¿Cómo podemos ayudarle?')}></textarea><span class="err" data-en="Required — please do not include sensitive medical details." data-es="Requerido — no incluya detalles médicos sensibles.">{'Requerido — no incluya detalles médicos sensibles.' if PAGE_LANG=='es' else 'Required — please do not include sensitive medical details.'}</span></div>
    <div class="field"><label class="checkrow"><input type="checkbox" data-required><span data-en="I understand this demonstration form is not a secure medical record." data-es="Entiendo que este formulario de demostración no es un registro médico seguro.">{'Entiendo que este formulario de demostración no es un registro médico seguro.' if PAGE_LANG=='es' else 'I understand this demonstration form is not a secure medical record.'}</span></label><span class="err" data-en="Please acknowledge to continue." data-es="Por favor confirme para continuar.">{'Por favor confirme para continuar.' if PAGE_LANG=='es' else 'Please acknowledge to continue.'}</span></div>
    <button class="btn btn-teal" type="submit" data-en="Send Inquiry" data-es="Enviar consulta">{'Enviar consulta' if PAGE_LANG=='es' else 'Send Inquiry'}</button>
  </form>
  <div class="form-confirm">{t('Demonstration only — inquiry NOT sent', 'Solo demostración — consulta NO enviada', 'h3')}
    {t('Your inquiry was not sent, so no one will follow up from this form. Your demonstration reference number:', 'Este formulario no transmitió su consulta y no habrá seguimiento a partir de él. Su número de referencia de demostración:', 'p')}
    <div class="ref-number">BPC-…</div></div></div>
</div><div>
  <div class="card">{t('Prefer to request directly?', '¿Prefiere solicitar directamente?', 'h3')}
  {t('Request a consultation or a second opinion — including if you are an international patient without insurance.', 'Solicite una consulta o una segunda opinión, también si es un paciente internacional sin seguro.', 'p')}
  <a class="btn btn-gold" href="booking.html" data-en="Request a Consultation" data-es="Solicitar una consulta">{'Solicitar una consulta' if PAGE_LANG=='es' else 'Request a Consultation'}</a></div>
  <div class="card" style="margin-top:18px">{t('Hours', 'Horario', 'h3')}
  {t('Monday–Friday 9:00 AM – 5:00 PM · Saturday 9:00 AM – 1:00 PM · Sunday closed', 'Lunes a viernes 9:00 AM – 5:00 PM · Sábado 9:00 AM – 1:00 PM · Domingo cerrado', 'p')}</div>
</div></div></div></section>
'''
    return page('Contact | Boston Pain Center', 'Contacto | Boston Pain Center', 'contact', body,
                desc_en='Contact Boston Pain Center in Hyde Park, Boston. Phone, address, hours, and directions.',
                desc_es='Contacte a Boston Pain Center — llame, visítenos o envíe una consulta.')

def build_privacy():
    body = page_hero('Privacy & Medical Disclaimer', 'Privacidad y descargo médico',
        'What this site is, and how we handle information', 'Cómo manejamos la información — y qué es este sitio',
        'Our privacy notice and medical disclaimer, in plain language, for bostonpaincenter.org.',
        'Aviso de privacidad y descargo médico en lenguaje claro para este sitio.')
    body += f'''
<section><div class="wrap" style="max-width:820px">
  <div class="card">{t('Privacy notice (website)', 'Aviso de privacidad (sitio web)', 'h3')}
  {t('This website is informational. Demonstration forms on this site do not transmit to a secure medical-record system. Please do not submit sensitive medical details through website forms until a HIPAA-compliant backend is connected and announced.',
     'Este sitio web es informativo. Los formularios de demostración de este sitio no se transmiten a un sistema seguro de registros médicos. Por favor no envíe detalles médicos sensibles a través de los formularios del sitio hasta que se conecte y anuncie un sistema compatible con HIPAA.', 'p')}</div>
  <div class="card" style="margin-top:18px">{t('Medical disclaimer', 'Descargo médico', 'h3')}
  {t('Content on this site — including articles, video tips, and podcast episodes — is for general education only and is not medical advice for your situation. It does not create a physician–patient relationship. Always seek the advice of your physician or another qualified health provider with questions about a medical condition.',
     'El contenido de este sitio — incluyendo artículos, consejos en video y episodios del podcast — es solo para educación general y no es consejo médico para su situación. No crea una relación médico–paciente. Siempre busque el consejo de su médico u otro proveedor de salud calificado si tiene preguntas sobre una condición médica.', 'p')}
  {t('Never disregard professional medical advice or delay seeking it because of something you read, heard, or saw here.',
     'Nunca ignore el consejo médico profesional ni demore en buscarlo por algo que leyó, escuchó o vio aquí.', 'p')}</div>
  <div class="card" style="margin-top:18px">{t('Investigational & off-label language', 'Lenguaje sobre investigación y uso fuera de indicación', 'h3')}
  {t('Some therapies discussed on this site — including certain stem cell, exosome, peptide, and ketamine applications — are investigational or used off-label. Availability follows careful physician evaluation and applicable law. Nothing on this site promises any outcome.',
     'Algunas terapias discutidas en este sitio — incluyendo ciertas aplicaciones de células madre, exosomas, péptidos y ketamina — son de investigación o de uso fuera de indicación. La disponibilidad sigue una cuidadosa evaluación médica y la ley aplicable. Nada en este sitio promete ningún resultado.', 'p')}</div>
  <div class="notice notice-emergency">{t('If you are experiencing a medical emergency, call 911 or go to your nearest emergency department immediately.',
     'Si está experimentando una emergencia médica, llame al 911 o acuda de inmediato al departamento de emergencias más cercano.', 'p')}</div>
</div></section>
'''
    return page('Privacy & Medical Disclaimer | Boston Pain Center', 'Privacidad y descargo | Boston Pain Center', 'privacy', body,
                desc_en='Privacy notice and medical disclaimer.',
                desc_es='Aviso de privacidad y descargo médico.')

# ============================ PRINTABLE GUIDES ============================
def guide_shell(title_en, title_es, inner):
    title = title_es if PAGE_LANG == 'es' else title_en
    return f'''<!DOCTYPE html>
<html lang="{PAGE_LANG}" data-default-lang="{PAGE_LANG}">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title data-en="{esc(title_en)}" data-es="{esc(title_es)}">{esc(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../assets/css/style.css">
<link rel="stylesheet" href="../assets/css/brand.css">
<link rel="stylesheet" href="../assets/css/bpc-bot.css"></head>
<body>
<div class="wrap no-print" style="padding:18px 22px;display:flex;justify-content:space-between;align-items:center">
  <a href="../patient-resources.html" style="font-weight:700" data-en="← Back to Resources" data-es="← Volver a recursos">{'← Volver a recursos' if PAGE_LANG=='es' else '← Back to Resources'}</a>
  <div style="display:flex;gap:10px;align-items:center">
    <div class="lang-toggle" role="group" aria-label="Language"><button data-lang="en">EN</button><button data-lang="es">ES</button></div>
    <button class="btn btn-teal btn-sm" onclick="window.print()" data-en="Print / Save PDF" data-es="Imprimir / Guardar PDF">{'Imprimir / Guardar PDF' if PAGE_LANG=='es' else 'Print / Save PDF'}</button>
  </div>
</div>
<main class="wrap"><div class="guide" style="margin:10px 0 40px">
  <p><strong>Boston Pain Center</strong> · <span data-en="188 Providence St, Hyde Park, MA 02136" data-es="188 Providence St, Hyde Park, MA 02136">188 Providence St, Hyde Park, MA 02136</span></p>
  {inner}
  <div class="notice notice-emergency no-print" style="margin-top:24px"><p style="margin:0" data-en="Medical emergency? Call 911." data-es="¿Emergencia médica? Llame al 911.">{'¿Emergencia médica? Llame al 911.' if PAGE_LANG=='es' else 'Medical emergency? Call 911.'}</p></div>
  <p class="kbd-hint" data-en="Educational material only, not medical advice. Bring your questions to the visit." data-es="Material educativo — no es consejo médico. Lleve sus preguntas a su visita.">{'Material educativo — no es consejo médico. Lleve sus preguntas a su visita.' if PAGE_LANG=='es' else 'Educational material only, not medical advice. Bring your questions to the visit.'}</p>
</div>
<div class="emergency-strip no-print" role="alert"><span data-en="Medical emergency? Call " data-es="¿Emergencia médica? Llame al ">¿Emergencia médica? Llame al </span><a href="tel:911">911</a></div>
</main>
<div id="bpc-bot" class="no-print">
  <div id="bpc-bot-panel" hidden>
    <div id="bpc-bot-head"><span id="bpc-bot-title"></span><button id="bpc-bot-close" type="button" aria-label="Close chat">×</button></div>
    <div id="bpc-bot-msgs" aria-live="polite"></div>
    <div id="bpc-bot-chips"></div>
    <form id="bpc-bot-form"><input id="bpc-bot-input" type="text" autocomplete="off"><button id="bpc-bot-send" type="submit">Send</button></form>
    <div id="bpc-bot-disc"></div>
  </div>
  <button id="bpc-bot-btn" type="button" aria-label="Chat with the visitor assistant"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M20 2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h12l4 4V4c0-1.1-.9-2-2-2Z"/><circle cx="8" cy="11" r="1.4" fill="#0B87AF"/><circle cx="12" cy="11" r="1.4" fill="#0B87AF"/><circle cx="16" cy="11" r="1.4" fill="#0B87AF"/></svg></button>
</div>
<script src="../assets/js/main.js"></script>
<script src="../assets/js/bpc-bot-data.js"></script>
<script src="../assets/js/bpc-bot.js"></script>
<script src="../assets/js/cms.js"></script>
</body></html>'''

def build_guide_crps():
    inner = f'''
{t('CRPS Preparation Checklist', 'Lista de verificación de preparación para CRPS', 'h2')}
{t('Bring these to your CRPS evaluation. The more complete your records are, the more we can do in one visit.',
   'Traiga estos elementos a su evaluación de CRPS — mientras más completos sean sus registros, más productiva será su visita.', 'p', 'lead')}
<h3 data-en="Records &amp; imaging" data-es="Registros e imágenes">{'Registros e imágenes' if PAGE_LANG=='es' else 'Records &amp; imaging'}</h3>
<ul class="checklist">
  <li data-en="Prior diagnoses and physician notes related to your pain" data-es="Diagnósticos previos y notas médicas relacionadas con su dolor">{'Diagnósticos previos y notas médicas relacionadas con su dolor' if PAGE_LANG=='es' else 'Prior diagnoses and physician notes related to your pain'}</li>
  <li data-en="MRI, X-ray, CT, or nerve study reports (and discs/USBs if you have them)" data-es="Informes de resonancia, rayos X, tomografía o estudios de nervios (y discos/USB si los tiene)">{'Informes de resonancia, rayos X, tomografía o estudios de nervios (y discos/USB si los tiene)' if PAGE_LANG=='es' else 'MRI, X-ray, CT, or nerve study reports (and discs/USBs if you have them)'}</li>
  <li data-en="Surgical or procedure reports, if any" data-es="Informes quirúrgicos o de procedimientos, si los hay">{'Informes quirúrgicos o de procedimientos, si los hay' if PAGE_LANG=='es' else 'Surgical or procedure reports, if any'}</li>
  <li data-en="Physical or occupational therapy notes" data-es="Notas de terapia física u ocupacional">{'Notas de terapia física u ocupacional' if PAGE_LANG=='es' else 'Physical or occupational therapy notes'}</li>
</ul>
<h3 data-en="Medications &amp; history" data-es="Medicamentos e historial">{'Medicamentos e historial' if PAGE_LANG=='es' else 'Medications &amp; history'}</h3>
<ul class="checklist">
  <li data-en="A complete medication list with doses, including over-the-counter medicines and supplements" data-es="Lista completa de medicamentos con dosis — incluyendo los de venta libre y suplementos">{'Lista completa de medicamentos con dosis — incluyendo los de venta libre y suplementos' if PAGE_LANG=='es' else 'A complete medication list with doses, including over-the-counter medicines and supplements'}</li>
  <li data-en="Allergies (medications, latex, contrast dye)" data-es="Alergias (medicamentos, látex, medio de contraste)">{'Alergias (medicamentos, látex, medio de contraste)' if PAGE_LANG=='es' else 'Allergies (medications, latex, contrast dye)'}</li>
  <li data-en="What treatments you have tried and how each worked" data-es="Qué tratamientos ha probado y cómo funcionó cada uno">{'Qué tratamientos ha probado y cómo funcionó cada uno' if PAGE_LANG=='es' else 'What treatments you have tried and how each worked'}</li>
</ul>
<h3 data-en="Your symptom notes" data-es="Sus notas de síntomas">{'Sus notas de síntomas' if PAGE_LANG=='es' else 'Your symptom notes'}</h3>
<ul class="checklist">
  <li data-en="When the pain started and what triggered it" data-es="Cuándo comenzó el dolor y qué lo desencadenó">{'Cuándo comenzó el dolor y qué lo desencadenó' if PAGE_LANG=='es' else 'When the pain started and what triggered it'}</li>
  <li data-en="Skin changes: color, temperature, swelling, sweating" data-es="Cambios en la piel: color, temperatura, hinchazón, sudoración">{'Cambios en la piel: color, temperatura, hinchazón, sudoración' if PAGE_LANG=='es' else 'Skin changes: color, temperature, swelling, sweating'}</li>
  <li data-en="What makes it better or worse (movement, touch, weather, stress)" data-es="Qué lo mejora o empeora (movimiento, tacto, clima, estrés)">{'Qué lo mejora o empeora (movimiento, tacto, clima, estrés)' if PAGE_LANG=='es' else 'What makes it better or worse (movement, touch, weather, stress)'}</li>
  <li data-en="How pain affects sleep, work, and daily activities" data-es="Cómo el dolor afecta el sueño, el trabajo y las actividades diarias">{'Cómo el dolor afecta el sueño, el trabajo y las actividades diarias' if PAGE_LANG=='es' else 'How pain affects sleep, work, and daily activities'}</li>
</ul>'''
    return guide_shell('CRPS Preparation Checklist', 'Lista de preparación para CRPS', inner)

def build_guide_prp():
    inner = f'''
{t('PRP Preparation Guide', 'Guía de preparación para PRP', 'h2')}
{t('How to prepare for your platelet-rich plasma visit, and how to recover after it.',
   'Cómo prepararse para — y recuperarse de — su visita de plasma rico en plaquetas.', 'p', 'lead')}
<h3 data-en="Before your visit" data-es="Antes de su visita">{'Antes de su visita' if PAGE_LANG=='es' else 'Before your visit'}</h3>
<ul class="checklist">
  <li data-en="Tell your physician about every medication you take, especially blood thinners and anti-inflammatories" data-es="Informe a su médico sobre todos los medicamentos — especialmente anticoagulantes y antiinflamatorios">{'Informe a su médico sobre todos los medicamentos — especialmente anticoagulantes y antiinflamatorios' if PAGE_LANG=='es' else 'Tell your physician about every medication you take, especially blood thinners and anti-inflammatories'}</li>
  <li data-en="Stay hydrated the day before and the day of" data-es="Manténgase hidratado el día anterior y el día de la visita">{'Manténgase hidratado el día anterior y el día de la visita' if PAGE_LANG=='es' else 'Stay hydrated the day before and the day of'}</li>
  <li data-en="Eat normally unless instructed otherwise" data-es="Coma normalmente a menos que se le indique lo contrario">{'Coma normalmente a menos que se le indique lo contrario' if PAGE_LANG=='es' else 'Eat normally unless instructed otherwise'}</li>
  <li data-en="Bring prior imaging of the treatment area" data-es="Traiga imágenes previas del área de tratamiento">{'Traiga imágenes previas del área de tratamiento' if PAGE_LANG=='es' else 'Bring prior imaging of the treatment area'}</li>
  <li data-en="Arrange a ride if the treatment area affects driving comfort" data-es="Organice transporte si el área de tratamiento afecta su comodidad al conducir">{'Organice transporte si el área de tratamiento afecta su comodidad al conducir' if PAGE_LANG=='es' else 'Arrange a ride if the treatment area affects driving comfort'}</li>
</ul>
<h3 data-en="After your visit" data-es="Después de su visita">{'Después de su visita' if PAGE_LANG=='es' else 'After your visit'}</h3>
<ul class="checklist">
  <li data-en="Expect mild soreness for a few days. That is common." data-es="Espere una molestia leve por unos días — esto es común">{'Espere una molestia leve por unos días — esto es común' if PAGE_LANG=='es' else 'Expect mild soreness for a few days. That is common.'}</li>
  <li data-en="Follow your physician’s guidance on activity and anti-inflammatory medications" data-es="Siga las indicaciones de su médico sobre actividad y medicamentos antiinflamatorios">{'Siga las indicaciones de su médico sobre actividad y medicamentos antiinflamatorios' if PAGE_LANG=='es' else 'Follow your physician’s guidance on activity and anti-inflammatory medications'}</li>
  <li data-en="Ice as directed; keep the area clean" data-es="Aplique hielo según lo indicado; mantenga el área limpia">{'Aplique hielo según lo indicado; mantenga el área limpia' if PAGE_LANG=='es' else 'Ice as directed; keep the area clean'}</li>
  <li data-en="Call us promptly for fever, severe swelling, or worsening pain" data-es="Llámenos de inmediato si tiene fiebre, hinchazón severa o empeoramiento del dolor">{'Llámenos de inmediato si tiene fiebre, hinchazón severa o empeoramiento del dolor' if PAGE_LANG=='es' else 'Call us promptly for fever, severe swelling, or worsening pain'}</li>
</ul>'''
    return guide_shell('PRP Preparation Guide', 'Guía de preparación para PRP', inner)

def build_guide_ketamine():
    inner = f'''
{t('Ketamine Visit Preparation Guide', 'Guía de preparación para la visita de ketamina', 'h2')}
{t('Screening, what to expect on infusion day, and aftercare at home.',
   'Evaluación, qué esperar el día de la infusión y cuidados posteriores.', 'p', 'lead')}
<h3 data-en="Screening" data-es="Evaluación">{'Evaluación' if PAGE_LANG=='es' else 'Screening'}</h3>
<ul class="checklist">
  <li data-en="Answer the medical and psychiatric screening honestly. Your safety depends on it." data-es="Complete la evaluación médica y psiquiátrica con honestidad — determina la seguridad y la candidatura">{'Complete la evaluación médica y psiquiátrica con honestidad — determina la seguridad y la candidatura' if PAGE_LANG=='es' else 'Answer the medical and psychiatric screening honestly. Your safety depends on it.'}</li>
  <li data-en="List all medications, substances, and supplements" data-es="Liste todos los medicamentos, sustancias y suplementos">{'Liste todos los medicamentos, sustancias y suplementos' if PAGE_LANG=='es' else 'List all medications, substances, and supplements'}</li>
  <li data-en="Disclose heart, liver, bladder, or psychiatric history in detail" data-es="Informe en detalle antecedentes cardíacos, hepáticos, vesicales o psiquiátricos">{'Informe en detalle antecedentes cardíacos, hepáticos, vesicales o psiquiátricos' if PAGE_LANG=='es' else 'Disclose heart, liver, bladder, or psychiatric history in detail'}</li>
</ul>
<h3 data-en="On infusion day" data-es="El día de la infusión">{'El día de la infusión' if PAGE_LANG=='es' else 'On infusion day'}</h3>
<ul class="checklist">
  <li data-en="A responsible adult must drive you home. No driving after the session." data-es="DEBE tener un adulto responsable que le lleve a casa — no conduzca después de la sesión">{'DEBE tener un adulto responsable que le lleve a casa — no conduzca después de la sesión' if PAGE_LANG=='es' else 'A responsible adult must drive you home. No driving after the session.'}</li>
  <li data-en="Follow fasting instructions given at screening" data-es="Siga las instrucciones de ayuno dadas en la evaluación">{'Siga las instrucciones de ayuno dadas en la evaluación' if PAGE_LANG=='es' else 'Follow fasting instructions given at screening'}</li>
  <li data-en="Wear comfortable clothing; bring a list of current medications" data-es="Use ropa cómoda; traiga una lista de sus medicamentos actuales">{'Use ropa cómoda; traiga una lista de sus medicamentos actuales' if PAGE_LANG=='es' else 'Wear comfortable clothing; bring a list of current medications'}</li>
  <li data-en="Keep the rest of the day calm and restful" data-es="Planifique un resto del día tranquilo y de descanso">{'Planifique un resto del día tranquilo y de descanso' if PAGE_LANG=='es' else 'Keep the rest of the day calm and restful'}</li>
</ul>
<h3 data-en="Aftercare" data-es="Cuidados posteriores">{'Cuidados posteriores' if PAGE_LANG=='es' else 'Aftercare'}</h3>
<ul class="checklist">
  <li data-en="Rest; avoid alcohol and driving for 24 hours" data-es="Descanse; evite el alcohol y conducir por 24 horas">{'Descanse; evite el alcohol y conducir por 24 horas' if PAGE_LANG=='es' else 'Rest; avoid alcohol and driving for 24 hours'}</li>
  <li data-en="Write down how you respond. It guides the ongoing plan" data-es="Anote su respuesta — guía el plan continuo">{'Anote su respuesta — guía el plan continuo' if PAGE_LANG=='es' else 'Write down how you respond. It guides the ongoing plan'}</li>
  <li data-en="Attend scheduled follow-ups; report side effects promptly" data-es="Asista a los seguimientos programados; reporte efectos secundarios de inmediato">{'Asista a los seguimientos programados; reporte efectos secundarios de inmediato' if PAGE_LANG=='es' else 'Attend scheduled follow-ups; report side effects promptly'}</li>
</ul>'''
    return guide_shell('Ketamine Visit Preparation Guide', 'Guía de preparación para ketamina', inner)

# ============================ MAIN ============================
def main():
    global PAGE_LANG
    os.makedirs(os.path.join(ROOT, 'guides'), exist_ok=True)
    jobs = [
        ('index.html', 'es', build_index),
        ('about.html', 'es', build_about),
        ('medical-city.html', 'es', lambda: build_medical_city('vision')),
        ('medical-city-mission.html', 'es', lambda: build_medical_city('mission')),
        ('adriana.html', 'es', build_memorial),
        ('dr-roberto-feliz.html', 'es', build_roberto),
        ('dr-eddie-feliz.html', 'es', build_eddie),
        ('pain-management.html', 'es', build_pain),
        ('regenerative-medicine.html', 'es', build_regen_hub),
        ('prp-therapy.html', 'es', build_prp),
        ('stem-cell-therapy.html', 'es', build_stem),
        ('exosome-therapy.html', 'es', build_exosome),
        ('peptide-therapy.html', 'es', build_peptide),
        ('ketamine-infusion.html', 'es', build_ketamine),
        ('crps-center.html', 'es', build_crps),
        ('telehealth.html', 'es', build_telehealth),
        ('second-opinions.html', 'es', build_second),
        ('professional-portal.html', 'es', build_professional),
        ('patient-portal.html', 'es', build_patient_portal),
        ('podcast.html', 'es', build_podcast),
        ('video-tips.html', 'es', build_tips),
        ('patient-resources.html', 'es', build_resources),
        ('booking.html', 'es', build_booking),
        ('contact.html', 'es', build_contact),
        ('privacy-disclaimer.html', 'es', build_privacy),
    ]
    for name, lang, fn in jobs:
        PAGE_LANG = lang
        write(name, fn())
    PAGE_LANG = 'es'
    write('guides/crps-preparation-checklist.html', build_guide_crps())
    write('guides/prp-preparation-guide.html', build_guide_prp())
    write('guides/ketamine-preparation-guide.html', build_guide_ketamine())
    # 404 page
    PAGE_LANG = 'es'
    notfound = page('Page Not Found | Boston Pain Center', 'Página no encontrada | Boston Pain Center', 'home',
        '<section><div class="wrap" style="text-align:center;padding:80px 0">' +
        t('Page not found', 'Página no encontrada', 'h1') +
        t('The page you are looking for does not exist or has moved.', 'La página que busca no existe o ha sido movida.', 'p') +
        '<a class="btn btn-teal" href="index.html" data-en="Back to Home" data-es="Volver al inicio">Volver al inicio</a></div></section>')
    write('404.html', notfound)
    # favicon
    fav = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><circle cx="32" cy="32" r="30" fill="#0a1c33"/><circle cx="32" cy="32" r="29" fill="none" stroke="#d4a24e" stroke-width="2"/><text x="32" y="43" font-family="Georgia,serif" font-size="34" font-weight="bold" fill="#d4a24e" text-anchor="middle">B</text></svg>'''
    with open(os.path.join(ROOT, 'assets', 'favicon.svg'), 'w') as f:
        f.write(fav)
    print('build complete')

if __name__ == '__main__':
    main()
