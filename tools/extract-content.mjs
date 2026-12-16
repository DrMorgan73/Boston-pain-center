// Extracts CURRENT site content into data/content.json (CMS seed). No invented text:
// every string is read from the generated HTML / content files in this repo.
import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const read = f => fs.readFileSync(path.join(ROOT, f), 'utf8');
const unesc = s => String(s||'').replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#39;/g,"'");
const attr = (tag,name)=>{ const m=tag.match(new RegExp(name+'="([^"]*)"')); return m?unesc(m[1]):''; };

const pageFiles = fs.readdirSync(ROOT).filter(f=>f.endsWith('.html')).sort()
  .concat(fs.readdirSync(path.join(ROOT,'guides')).filter(f=>f.endsWith('.html')).sort().map(f=>'guides/'+f));

const pages = {};
for (const file of pageFiles) {
  const html = read(file);
  const slug = file.replace(/\.html$/,'');
  const titleTag = (html.match(/<title[^>]*>/)||[''])[0];
  const descTag = (html.match(/<meta name="description"[^>]*>/)||[''])[0];
  const strings = [];
  for (const m of html.matchAll(/<[^>]*\bdata-en="([^"]*)"[^>]*\bdata-es="([^"]*)"[^>]*>/g))
    strings.push({ en: unesc(m[1]), es: unesc(m[2]) });
  const placeholders = [];
  for (const m of html.matchAll(/data-en-ph="([^"]*)"[^>]*data-es-ph="([^"]*)"/g))
    placeholders.push({ en: unesc(m[1]), es: unesc(m[2]) });
  pages[slug] = { file, enabled: true,
    seo: { title:{en:attr(titleTag,'data-en'),es:attr(titleTag,'data-es')},
           description:{en:attr(descTag,'data-en'),es:attr(descTag,'data-es')} },
    strings, placeholders };
}

const index = read('index.html');
const pair = (re)=>{ const m=index.match(re); return m?{en:unesc(m[1]),es:unesc(m[2])}:{en:'',es:''}; };
const hero = {
  eyebrow: pair(/<span class="eyebrow" data-en="([^"]*)" data-es="([^"]*)">Boston Pain Center/),
  h1: pair(/<h1 data-en="([^"]*)" data-es="([^"]*)">/),
  lead: pair(/<p class="lead" data-en="([^"]*)" data-es="([^"]*)">/),
  ctas: [...index.matchAll(/<div class="hero-ctas">([\s\S]*?)<\/div>/g)][0][1]
    .match(/<a class="btn[^"]*" href="([^"]*)" data-en="([^"]*)" data-es="([^"]*)">/g)
    .map(a=>({ href:attr(a,'href'), label:{en:attr(a,'data-en'),es:attr(a,'data-es')} })),
  badges: [...(index.match(/<div class="hero-badges">([\s\S]*?)<\/div>/)||['',''])[1]
    .matchAll(/<span data-en="([^"]*)" data-es="([^"]*)">/g)].map(m=>({en:unesc(m[1]),es:unesc(m[2])})),
};
// services = first grid-4 cards on homepage
const svcBlock = (index.match(/<div class="grid grid-4">([\s\S]*?)<\/div><\/section>/)||['',''])[1];
const services = [...svcBlock.matchAll(/<div class="icon-badge">([^<]*)<\/div><h3 data-en="([^"]*)" data-es="([^"]*)">[\s\S]*?<p data-en="([^"]*)" data-es="([^"]*)">[\s\S]*?<a class="card-link" href="([^"]*)"/g)]
  .map(m=>({ icon:m[1], title:{en:unesc(m[2]),es:unesc(m[3])}, desc:{en:unesc(m[4]),es:unesc(m[5])}, href:m[6] }));
const condBlock = (index.match(/Conditions we evaluate[\s\S]*?<div class="hero-badges"[^>]*>([\s\S]*?)<\/div>/)||['',''])[1];
const conditions = [...condBlock.matchAll(/<span data-en="([^"]*)" data-es="([^"]*)">/g)].map(m=>({en:unesc(m[1]),es:unesc(m[2])}));
const doctors = [...index.matchAll(/<div class="card doc-card">([\s\S]*?)<\/div>\s*<\/div>/g)].map(m=>{
  const b=m[1];
  const name=b.match(/<h3 data-en="([^"]*)" data-es="([^"]*)">/);
  const role=b.match(/<p class="doc-role" data-en="([^"]*)" data-es="([^"]*)">/);
  const note=b.match(/<span class="verify-note" data-en="([^"]*)" data-es="([^"]*)">/);
  const img=b.match(/<img class="doc-photo" src="([^"]*)"/);
  const href=b.match(/<a class="btn[^"]*"[^>]*href="([^"]*)"/);
  return { name:{en:unesc(name[1]),es:unesc(name[2])}, role:{en:unesc(role[1]),es:unesc(role[2])},
           note:{en:unesc(note[1]),es:unesc(note[2])}, photo: img?img[1]:'', href: href?href[1]:'' };
});
const pricing = JSON.parse(read('content/pricing.json'));
const bot = read('assets/js/bpc-bot-data.js');
const greet = bot.match(/id: "greeting",[\s\S]*?a: \{ en: "([^"]*)",\s*\n?\s*es: "([^"]*)" \}/);

const content = {
  version: 1,
  identity: { name:'Boston Pain Center', phone:'(617) 361-2166', phoneHref:'tel:+16173612166',
    address:{en:'188 Providence St, Hyde Park, MA 02136',es:'188 Providence St, Hyde Park, MA 02136'},
    hours:{en:'Monday–Friday 9:00 AM – 5:00 PM · Saturday 9:00 AM – 1:00 PM · Sunday closed',
           es:'Lunes a viernes 9:00 AM – 5:00 PM · Sábado 9:00 AM – 1:00 PM · Domingo cerrado'},
    email:'' },
  banner: { enabled:false, text:{en:'',es:''}, link:'' },
  hero, services, conditions, doctors,
  nav: [
    ['index.html','Home','Inicio'],['about.html','About','Nosotros'],['medical-city.html','Medical City of Boston','Medical City of Boston'],
    ['adriana.html','In Memory','En memoria'],
    [null,'Physicians','Médicos',[['dr-roberto-feliz.html','Dr. Roberto Feliz','Dr. Roberto Feliz'],['dr-eddie-feliz.html','Dr. Eddie Feliz','Dr. Eddie Feliz']]],
    ['pain-management.html','Pain Management','Manejo del dolor'],
    [null,'Regenerative','Regenerativa',[['regenerative-medicine.html','Overview','Resumen'],['prp-therapy.html','PRP Therapy','Terapia PRP'],['stem-cell-therapy.html','Stem Cell Therapy','Terapia con células madre'],['exosome-therapy.html','Exosome Therapy','Terapia con exosomas'],['peptide-therapy.html','Peptide Therapy','Terapia con péptidos']]],
    ['crps-center.html','CRPS Center','Centro de CRPS'],['ketamine-infusion.html','Ketamine','Ketamina'],
    ['telehealth.html','Telehealth','Telesalud'],['second-opinions.html','Second Opinions','Segundas opiniones'],
    [null,'Media','Medios',[['podcast.html','Podcast','Podcast'],['video-tips.html','Daily Video Tips','Consejos diarios en video']]],
    ['patient-resources.html','Resources','Recursos'],['professional-portal.html','Professionals','Profesionales'],['contact.html','Contact','Contacto'],
  ].map(([href,en,es,kids])=>({ href, label:{en,es}, children:(kids||[]).map(([h,e,s])=>({href:h,label:{en:e,es:s}})) })),
  footer: { columns: [
    { title:{en:'Centers',es:'Centros'}, links:[['pain-management.html','Pain Management','Manejo del dolor'],['regenerative-medicine.html','Regenerative Medicine','Medicina regenerativa'],['crps-center.html','CRPS Center','Centro de CRPS'],['ketamine-infusion.html','Ketamine Infusion Center','Centro de infusión de ketamina']] },
    { title:{en:'Patients',es:'Pacientes'}, links:[['booking.html','Request a Consultation','Solicitar una consulta'],['telehealth.html','Telehealth','Telesalud'],['second-opinions.html','Second Opinions','Segundas opiniones'],['patient-resources.html','Patient Resources','Recursos para pacientes'],['podcast.html','Podcast','Podcast'],['video-tips.html','Daily Video Tips','Consejos diarios en video']] },
    { title:{en:'Practice',es:'Práctica'}, links:[['about.html','About','Nosotros'],['feliz-foundation.html','FELIZ Foundation','Fundación FELIZ'],['dr-roberto-feliz.html','Dr. Roberto Feliz','Dr. Roberto Feliz'],['dr-eddie-feliz.html','Dr. Eddie Feliz','Dr. Eddie Feliz'],['professional-portal.html','Professional Portal','Portal profesional'],['contact.html','Contact','Contacto'],['privacy-disclaimer.html','Privacy & Medical Disclaimer','Privacidad y descargo médico']] },
  ].map(c=>({ title:c.title, links:c.links.map(([href,en,es])=>({href,label:{en,es}})) })),
    social:{ youtube:'https://www.youtube.com/@hydeparkpainmanagement1651', facebook:'https://www.facebook.com/Bostonpaincenter', instagram:'' } },
  media: { logo:'assets/images/boston-pain-center-logo-reversed.png', heroImage:'', slots:{} },
  booking: { enabled:true, demoOnly:true,
    notice:{ en:'This request form is a demonstration until a HIPAA-compliant backend is connected. Please do not enter sensitive medical details.',
             es:'Este formulario de solicitud es una demostración hasta que se conecte un sistema compatible con HIPAA. Por favor no ingrese detalles médicos sensibles.' },
    note:{ en:pricing.note_en, es:pricing.note_es },
    services: pricing.services.map(s=>({ id:s.id, name:{en:s.name_en,es:s.name_es}, desc:{en:s.desc_en,es:s.desc_es} })) },
  chatbot: { enabled:true, title:{en:'Boston Pain Center Assistant',es:'Asistente de Boston Pain Center'},
    greeting:{ en:greet?greet[1]:'', es:greet?greet[2]:'' } },
  theme: { colors:{ primary:'#0B87AF', accent:'#A5D9F4', background:'#faf6ef', text:'#1E2B2B', header:'#0a1c33' },
    fonts:{ display:'Sora', body:'Inter' }, headerStyle:'dark', heroLayout:'standard', heroImage:'',
    buttonStyle:'pill', sectionOrder:['hero','centers','physicians','conditions','why','learn','cta'], hiddenSections:[] },
  pages,
};
fs.mkdirSync(path.join(ROOT,'data'),{recursive:true});
fs.writeFileSync(path.join(ROOT,'data/content.json'), JSON.stringify(content,null,1));
const total = Object.values(pages).reduce((n,p)=>n+p.strings.length,0);
console.log(`pages=${Object.keys(pages).length} strings=${total} services=${services.length} conditions=${conditions.length} doctors=${doctors.length} hero="${hero.h1.en}"`);
