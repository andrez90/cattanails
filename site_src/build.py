#!/usr/bin/env python3
"""Genera el sitio de Catta Nails 29 en dos variantes:
   dist/  -> paquete para desplegar (CSS/JS externos, URLs limpias, headers de seguridad)
   art/   -> vista previa (CSS/JS en línea, enlaces relativos) para publicar como artifact."""
import json, os, shutil, sys, re, textwrap
from urllib.parse import quote
SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
DIMS = json.load(open(os.path.join(ROOT, 'site', 'dims.json')))
CSS = open(os.path.join(SRC, 'styles.css')).read()

# Fuentes alojadas en el propio sitio (site/fonts, subconjunto latino, variables): sin pedir nada a Google
# antes del permiso (RGPD) y sin abrir conexiones a otros dominios. Se precargan las dos que pinta la primera pantalla.
LATIN = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
FONTFILES = [('Cormorant Garamond', 'normal', '300 700', 'cormorant'), ('Cormorant Garamond', 'italic', '300 700', 'cormorant-italic'),
             ('DM Sans', 'normal', '100 1000', 'dmsans'), ('Marcellus', 'normal', '400', 'marcellus')]
def fontface(p):
    return ''.join(f"@font-face{{font-family:'{f}';font-style:{s};font-weight:{w};font-display:swap;src:url({p}{n}.woff2) format('woff2');unicode-range:{LATIN}}}" for f, s, w, n in FONTFILES)
def font_preload(p):
    return ''.join(f'<link rel="preload" href="{p}{n}.woff2" as="font" type="font/woff2" crossorigin>' for n in ('cormorant', 'dmsans'))
CSS += """
h1 .mark,h1 .sub{display:block}
h1 .sub{font-family:var(--sans);font-weight:400}
.crumbs{font-size:13px;color:var(--muted);padding-top:22px}
.crumbs a{text-decoration:none}
.crumbs a:hover{text-decoration:underline}
.shead{display:grid;grid-template-columns:1.1fr .9fr;gap:40px;align-items:center;padding-block:36px 70px}
.shead h1{font-size:clamp(40px,6vw,78px);line-height:1}
.shead p{color:var(--muted);max-width:50ch;font-size:17px;margin:18px 0 24px}
.svc3{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.svc3 .box h3{font-size:32px}
.price{font-size:13px;color:var(--gold);font-weight:600;letter-spacing:.04em}
.ctaband{text-align:center;display:grid;gap:18px;justify-items:center;padding-block:80px}
.ctaband h2{font-size:clamp(34px,5vw,60px);line-height:1.02}
@media(max-width:860px){.shead{grid-template-columns:1fr}.svc3{grid-template-columns:1fr}}
"""
JS = open(os.path.join(SRC, 'app.js')).read()
JSART = JS.replace('/* ---------- reservas del salón', open(os.path.join(SRC, 'demo.js')).read() + '\n/* ---------- reservas del salón', 1)

BRAND = 'Catta Nails 29'
DOM = os.environ.get('SITE_DOMAIN', 'https://cattanails.netlify.app').rstrip('/')  # dominio publicado en Netlify; para uno propio: SITE_DOMAIN=https://tudominio.es
IG = 'https://www.instagram.com/catta_nails29/'
DM = 'https://ig.me/m/catta_nails29'
TALLY = 'https://tally.so/r/wA1aPo'
POLICY_VERSION = 'v1-2026-11'
SB_URL = 'https://sleckhpzbqbwlvqevtbc.supabase.co'  # proyecto Supabase propio de Catta Nails
SB_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InNsZWNraHB6YnFid2x2cWV2dGJjIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTQ5NDk3ODYsImV4cCI6MjExMDUyNTc4Nn0.qUC3EIjda94GwfYW6IKRaOzUr9XpfL3fLXnkyGBMJek'  # clave pública (anon)  # clave pública (anon): segura en el navegador, el acceso real lo limitan RLS y las funciones catta_*
WA_PLACEHOLDER = '34602447102'  # WhatsApp de Pilar (+34 602 44 71 02). También se cambia desde el panel.
WAN = re.sub(r'\D', '', os.environ.get('WA_NUMBER', WA_PLACEHOLDER))  # WhatsApp de Pilar, solo dígitos con prefijo (ej. 34600123456). Vacío = botón oculto.

PAGES = {  # clave: (url dist, archivo art, archivo dist)
    'home': ('/', 'index.html', 'index.html'),
    'form': ('/formacion', 'formacion.html', 'formacion.html'),
    'svc': ('/unas-alcantarilla', 'unas-alcantarilla.html', 'unas-alcantarilla.html'),
    'legal': ('/aviso-legal-privacidad', 'aviso-legal-privacidad.html', 'aviso-legal-privacidad.html'),
    'thanks': ('/gracias', 'gracias.html', 'gracias.html'),
    'book': ('/reservar', 'reservar.html', 'reservar.html'),
    'bookok': ('/reserva-enviada', 'reserva-enviada.html', 'reserva-enviada.html'),
    'manage': ('/mi-cita', 'mi-cita.html', 'mi-cita.html'),
    'admin': ('/admin', 'admin.html', 'admin.html'),
    'card': ('/tarjeta', 'tarjeta.html', 'tarjeta.html'),
}

def lens(title, desc):
    assert len(title) <= 60, (len(title), title)
    assert len(desc) <= 155, (len(desc), desc)

def make(mode):
    art = mode == 'art'
    L = (lambda k: PAGES[k][1]) if art else (lambda k: PAGES[k][0])
    IMGP = 'img/' if art else '/img/'
    FONTP = 'fonts/' if art else '/fonts/'
    def IM(n, alt, cls='', lazy=True, prio=False):
        w, h = DIMS[n]
        a = ' loading="lazy"' if lazy and not prio else ''
        if prio: a = ' fetchpriority="high"'
        c = f' class="{cls}"' if cls else ''
        return f'<img{c} src="{IMGP}{n}.webp" width="{w}" height="{h}" alt="{alt}"{a}>'

    def head(key, title, desc, ld=None, noindex=False, full=True, canon=None):
        lens(title, desc)
        url = DOM + (PAGES[key][0] if key != 'home' else '/')
        h = [f'<title>{title}</title>',
             '<meta name="claude:viewport-fit-sides" content="cover">' if (art and not full) else '',
             '<meta charset="utf-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">' if full else '',
             f'<meta name="description" content="{desc}">',
             '<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">',
             f'<link rel="canonical" href="{canon or url}">',
             '<meta name="theme-color" content="#560d2b">',
             f'<meta property="og:type" content="website"><meta property="og:locale" content="es_ES"><meta property="og:site_name" content="{BRAND}">',
             f'<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}">',
             f'<meta property="og:image" content="{DOM}/img/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
             '<meta name="twitter:card" content="summary_large_image">',
             f'<meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{desc}"><meta name="twitter:image" content="{DOM}/img/og.jpg">',
             f'<meta name="img-base" content="{IMGP}"><meta name="formacion-url" content="{L("form")}"><meta name="ga-id" content="GTM-59539NV3"><meta name="sb-url" content="{SB_URL}"><meta name="sb-key" content="{SB_KEY}"><meta name="legal-url" content="{L("legal")}"><meta name="manage-url" content="{L("manage")}"><meta name="card-url" content="{L("card")}"><meta name="policy-v" content="{POLICY_VERSION}"><meta name="book-url" content="{L("book")}">']
        if not art:
            h += ['<link rel="icon" href="/favicon.svg" type="image/svg+xml">', '<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">',
                  '<link rel="manifest" href="/site.webmanifest">']
        h.append(font_preload(FONTP))
        h.append('<style>[hidden]{display:none!important}' + fontface(FONTP) + CSS + '</style>' if art else '<link rel="stylesheet" href="/styles.css">')
        if ld:
            h.append('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>')
        return '\n'.join(x for x in h if x)

    def header(cur, book_label='Reservar cita', book_href=None, book_evt='reserva_click'):
        book_href = book_href or L('book')
        def tab(k, label):
            c = ' aria-current="page"' if cur == k else ''
            return f'<a href="{L(k)}"{c}>{label}</a>'
        ext = ' target="_blank" rel="noopener"' if book_href.startswith('http') else ''
        return f'''<a class="skip" href="#main">Saltar al contenido</a><div id="prog" aria-hidden="true"></div><p class="aviso" data-k="site.aviso" role="status" hidden></p>
<header class="top"><div class="wrap bar">
<a class="logo" href="{L('home')}" aria-label="Catta Nails, inicio">CATTA<small>NAILS</small></a>
<nav class="tabs" aria-label="Secciones del sitio">{tab('home','Salón')}<a class="tab-x" href="{L('home')}#galeria">Trabajos</a>{tab('form','Formación')}</nav>
<div class="tools"><button type="button" class="icon-btn" id="theme" aria-label="Cambiar entre tema claro y oscuro">◐</button>
<a class="book-sm" href="{book_href}"{ext} data-evt="{book_evt}">{book_label}</a></div></div></header>'''

    WAI = '<svg class="wai" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path d="M12 3C6.9 3 3 6.6 3 11.1c0 2.3 1 4.3 2.7 5.8L5 21l4.3-1.9c.9.2 1.8.3 2.7.3 5.1 0 9-3.6 9-8.1S17.1 3 12 3z" fill="currentColor"/><circle cx="8.2" cy="11.2" r="1.2" fill="#fff"/><circle cx="12" cy="11.2" r="1.2" fill="#fff"/><circle cx="15.8" cy="11.2" r="1.2" fill="#fff"/></svg>'
    def sticky(a, b):
        def btn(x, solid):
            lab, href, evt = x
            ext = '' if href.startswith('#') or href.startswith('/') or not href.startswith('http') else ' target="_blank" rel="noopener"'
            ic = WAI if evt == 'wa_click' else ''
            cl = ' wa' if evt == 'wa_click' else ''
            return f'<a class="pill{" solid" if solid else ""}{cl}" href="{href}"{ext} data-evt="{evt}">{ic}{lab}</a>'
        return f'<div class="sticky-cta">{btn(a, True)}{btn(b, False)}</div>'

    WAI = '<svg class="wai" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" focusable="false"><path d="M12 3C6.9 3 3 6.6 3 11.1c0 2.3 1 4.3 2.7 5.8L5 21l4.3-1.9c.9.2 1.8.3 2.7.3 5.1 0 9-3.6 9-8.1S17.1 3 12 3z" fill="currentColor"/><circle cx="8.2" cy="11.2" r="1.2" fill="#fff"/><circle cx="12" cy="11.2" r="1.2" fill="#fff"/><circle cx="15.8" cy="11.2" r="1.2" fill="#fff"/></svg>'
    def wa(msg):
        return f'https://wa.me/{WAN}?text={quote(msg)}'
    def wabtn(label='Escribir por WhatsApp', msg='Hola Pilar, quiero reservar una cita en Catta Nails.', solid=False, evt='wa_click'):
        if not WAN: return ''
        return f'<a class="pill{" solid" if solid else ""} wa" href="{wa(msg)}" target="_blank" rel="noopener" data-evt="{evt}">{WAI}{label}</a>'
    def salon_sticky():
        b = ('WhatsApp', wa('Hola Pilar, quiero reservar una cita en Catta Nails.'), 'wa_click') if WAN else ('Ver curso', L('form'), 'curso_click')
        return sticky(('Reservar cita', L('book'), 'reserva_click'), b)

    def footer():
        return f'''<div class="wrap"><footer class="foot">
<div class="fgrid"><div><a class="logo" href="{L('home')}">CATTA<small>NAILS</small></a><p style="color:var(--muted);margin:10px 0 0;max-width:34ch;font-size:14px">Base Rubber, Soft Gel, Dual Form y cursos de uñas en Alcantarilla, Murcia.</p></div>
<nav class="flinks" aria-label="Pie de página"><a href="{L('home')}">Salón</a><a href="{L('form')}">Formación</a><a href="{L('book')}">Reservar cita</a><a href="{L('svc')}">Uñas en Alcantarilla</a><a href="{IG}" target="_blank" rel="noopener">Instagram</a><a href="{L('legal')}">Aviso legal y privacidad</a><a href="{L('legal')}#cookies">Política de cookies</a><a href="{L('legal')}#cookies" data-cookies>Configurar cookies</a><a href="{L('admin')}" rel="nofollow">Acceso Pilar</a></nav></div>
<small>© <span data-year>2026</span> Catta Nails 29, Alcantarilla, Murcia (España) · Hecho por <a href="https://baltiumtech.com" target="_blank" rel="noopener">baltiumtech.com</a></small></footer></div>
<div class="consent" id="consent" hidden role="dialog" aria-labelledby="consentT"><p><strong id="consentT">Cookies de analítica</strong><br>Catta Nails 29 quiere usar cookies de Google Analytics para contar visitas y saber qué páginas funcionan mejor. Solo se activan si pulsas «Aceptar». Si rechazas, la web funciona igual. Puedes cambiar de opinión cuando quieras en «Configurar cookies», al final de la página. <a href="{L('legal')}#cookies">Más información</a>.</p><div class="row"><button type="button" id="cAcc">Aceptar</button><button type="button" id="cRej">Rechazar</button></div></div>'''

    def page(key, title, desc, body, ld=None, noindex=False, full=None, canon=None):
        isfull = (not art) or key != 'home'
        body = re.sub(r'<span class="eyebrow"[^>]*>.*?</span>', '', body)
        body = body.replace(' style="margin-top:12px"', '')
        hd = head(key, title, desc, ld, noindex, full=isfull, canon=canon)
        script = f'<script>{JSART}</script>' if art else '<script src="/app.js" defer></script>'
        if isfull:
            return f'<!doctype html>\n<html lang="es-ES"><head>\n{hd}\n</head><body>\n{body}\n{script}\n</body></html>'
        return f'{hd}\n{body}\n{script}'

    crumb = lambda items: {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": DOM + u} for i, (n, u) in enumerate(items)]}
    ORG = {"@type": ["BeautySalon", "NailSalon", "LocalBusiness"], "@id": DOM + "/#salon", "name": BRAND, "url": DOM + "/",
           "image": [DOM + "/img/og.jpg", DOM + "/img/portada.webp", DOM + "/img/salon.webp"], "logo": DOM + "/img/icon-512.png",
           "description": "Salón de uñas en Alcantarilla (Murcia): Base Rubber, Soft Gel, Dual Form y nail art a mano alzada. También cursos presenciales de manicura.",
           "address": {"@type": "PostalAddress", "addressLocality": "Alcantarilla", "addressRegion": "Región de Murcia", "addressCountry": "ES"},
           "areaServed": ["Alcantarilla", "Murcia"], "telephone": "+" + WAN if WAN else None, "priceRange": "€€",
           "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": o, "closes": c} for o, c in (("09:00", "14:00"), ("16:00", "20:00"))],
           "sameAs": [IG], "founder": {"@type": "Person", "name": "Pilar Navarrete", "jobTitle": "Técnica de uñas y formadora", "hasCredential": [{"@type": "EducationalOccupationalCredential", "name": "Master Aplicador"}, {"@type": "EducationalOccupationalCredential", "name": "Future Instructor"}]},
           "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Servicios de uñas", "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}} for n in ("Manicura semipermanente", "Base Rubber", "Extensiones Soft Gel", "Extensiones Dual Form", "Pedicura")]},
           "potentialAction": {"@type": "ReserveAction", "name": "Reservar cita", "target": {"@type": "EntryPoint", "urlTemplate": DOM + "/reservar"}}}
    ORG = {k: v for k, v in ORG.items() if v is not None}

    out = {}
    # Técnicas del salón: (clave, nombre, servicio de la agenda, para quién, qué es, fotos)
    TECS = [('rubber', 'Base Rubber', 'Manos con refuerzo (rubber o builder)',
             'Si tus uñas se doblan, se pelan o se rompen.',
             'Una base flexible que nivela y refuerza tu uña natural. Encima va el color o el diseño, y aguanta hasta tu próxima cita sin levantarse.',
             ['br1', 'br3', 'br2']),
            ('soft', 'Soft Gel', 'Extensiones (polygel)',
             'Si quieres largo y forma perfecta en menos tiempo.',
             'Extensiones de gel suave que se adhieren sobre tu uña. Quedan ligeras, finas y con la forma exacta que elijas: almendra, cuadrada o bailarina.',
             ['sg2', 'sg1', 'sg3']),
            ('dual', 'Dual Form', 'Extensiones (polygel)',
             'Si buscas una extensión resistente y bien proporcionada.',
             'Moldes superiores rellenos de polygel que dan a cada uña el mismo grosor y la misma curva. El resultado es uniforme, fuerte y natural.',
             ['df2', 'df3', 'df1'])]
    TEC_ALT = {'br1': 'Base Rubber con french y flor rosa pintada a mano', 'br2': 'Base Rubber en vino con flores y animal print', 'br3': 'Base Rubber nude con líneas negras y plata',
               'sg1': 'Soft Gel almendra en vino con flor pintada', 'sg2': 'Soft Gel almendra con french, lazo en relieve y pan de oro', 'sg3': 'Soft Gel almendra negra con perfilado',
               'df1': 'Dual Form cuadrada en lila', 'df2': 'Dual Form con french rojo, flor y pan de oro', 'df3': 'Dual Form con degradado lila y mariposa pintada', 'df4': 'Dual Form con french blanco y brillo'}
    def bk(service, design=''):
        h = L('book') + '#s=' + quote(service)
        return h + ('&d=' + quote(design) if design else '')
    TECSERV = {t[0]: t[2] for t in TECS}
    TECSERV['french'] = 'Manos semipermanente'
    # Galería del salón: (imagen, nombre, técnica). Añadir aquí las fotos nuevas.
    GCATS = [('todo', 'Todos'), ('rubber', 'Base Rubber'), ('soft', 'Soft Gel'), ('dual', 'Dual Form'), ('french', 'French clásico')]
    GALLERY = [('df2', 'French rojo con flor y oro', 'dual'), ('br1', 'French con flor a mano', 'rubber'), ('sg2', 'Almendra con lazo 3D', 'soft'),
               ('br3', 'Líneas negras y plata', 'rubber'), ('df3', 'Degradado con mariposa', 'dual'), ('sg1', 'Vino con flor pintada', 'soft'),
               ('br2', 'Vino, flores y animal print', 'rubber'), ('sg3', 'Almendra negra perfilada', 'soft'), ('df1', 'Lila liso', 'dual'),
               ('fr1', 'French cuadrado', 'french'), ('df4', 'French con brillo', 'dual'), ('fr2', 'French corto natural', 'french')]
    GNAME = dict(GCATS)
    def galt(n, nm, c):
        return TEC_ALT.get(n, f'{nm}, uñas hechas por Pilar en Catta Nails 29')
    # Muro de alumnas: fotos reales de graduadas (sin nombres en la web).
    ALUMNAS = [('c5', 'Inicio en el mundo de las uñas'), ('c1', 'Perfeccionamiento'), ('c6', 'Inicio en el mundo de las uñas'), ('c2', 'Perfeccionamiento')]

    # ---------------- INICIO ----------------
    faq = lambda items: ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in items)
    TEC_FAQ = [('¿Qué es la Base Rubber?', 'Es una base de gel flexible que se aplica sobre tu uña natural para nivelarla y reforzarla. Es ideal si tus uñas son finas o se rompen, y sobre ella se pone el color o el diseño.'),
               ('¿Qué diferencia hay entre Soft Gel y Dual Form?', 'Las dos son extensiones. Soft Gel usa puntas de gel suave ya formadas y es más rápida; Dual Form usa moldes que se rellenan de polygel y da una extensión más resistente. Pilar te recomienda la que mejor va con tu uña y tu día a día.'),
               ('¿Solo hacéis french?', 'No. El french se hace y se hace bien, pero también nail art a mano alzada: flores, mariposas, relieves, pan de oro, degradados y colores lisos.')]
    home_faq = [('¿Cómo reservo una cita en el salón?', f'Desde la <a href="{L("book")}">página de reservas</a>: eliges servicio, día y hora libre en un minuto. Tu hora queda reservada al momento y puedes cancelarla o cambiarla tú misma.'),
                *TEC_FAQ,
                ('¿Dónde está el salón?', 'En Alcantarilla, Murcia (España). Te damos la dirección exacta al confirmar tu cita.'),
                ('¿Necesito experiencia para el curso?', f'No. El curso <a href="{L("form")}">Inicio en el mundo de las uñas</a> está pensado para empezar desde cero. Si ya trabajas, tienes el curso de Perfeccionamiento.')]
    HSCENES = [('portada', 'Nail art a mano', 'Uñas almendra con nail art negro, french y pedrería hechas por Pilar', 'Manos semipermanente'),
               ('br1', 'Base Rubber', 'Base Rubber con french y flor rosa pintada a mano', 'Manos con refuerzo (rubber o builder)'),
               ('sg1', 'Soft Gel', 'Soft Gel almendra en vino con flor pintada', 'Extensiones (polygel)'),
               ('df2', 'Dual Form', 'Dual Form con french rojo, flor y pan de oro', 'Extensiones (polygel)')]
    def tec_block(i, t):
        k, nm, sv, who, what, ph = t
        vid = ''
        if k == 'soft':
            vid = f'<button type="button" class="tvid" data-src="{"vid/" if art else "/vid/"}softgel.mp4" data-poster="{IMGP}softgel-poster.webp" aria-label="Ver vídeo de Soft Gel, 8 segundos"><span>Ver en vídeo</span></button>'
        imgs = ''.join(IM(p, TEC_ALT[p], 'tp tp' + str(j + 1)) for j, p in enumerate(ph))
        return f'''<article class="tec tec-{k}" id="{k}"><div class="tec-ph">{imgs}{vid}</div>
<div class="tec-tx"><span class="tec-n">0{i + 1}</span><h3>{nm}</h3><p class="tec-who">{who}</p><p>{what}</p>
<a class="ulink" href="{bk(sv, nm)}" data-evt="reserva_click">Reservar con {nm}</a></div></article>'''
    home = f'''{header('home')}
<main id="main">
<section class="hsc" id="hsc" aria-label="Catta Nails, uñas hechas a mano">
<div class="hsc-bar" id="hscBar" aria-hidden="true"></div>
<div class="hsc-pin">
<div class="hsc-vwrap" id="hscV"><video id="hscVid" src="{'vid/' if art else '/vid/'}hero-scrub.mp4" poster="{IMGP}hero-poster.webp" muted playsinline preload="auto" tabindex="-1" aria-hidden="true"></video></div>
<div class="hsc-shade"></div>
<div class="hsc-ch" data-i="0"><p class="hsc-k">Salón de uñas y formación · Alcantarilla, Murcia</p><h1>Uñas en Alcantarilla: Base Rubber, Soft Gel y Dual Form</h1><p>Uñas hechas a mano por Pilar, con acabados que duran, y cursos de uñas en Murcia.</p></div>
<div class="hsc-ch" data-i="1"><p class="hsc-k">Base Rubber</p><h2>Base Rubber en Alcantarilla</h2><p>Refuerzo para uñas naturales: más fuertes, con nail art y flores hechas a mano.</p></div>
<div class="hsc-ch" data-i="2"><p class="hsc-k">Soft Gel</p><h2>Extensiones Soft Gel</h2><p>Largo almendrado natural y ligero, con brillo de espejo y pedrería.</p></div>
<div class="hsc-ch" data-i="3"><p class="hsc-k">Dual Form</p><h2>Dual Form y cursos de uñas en Murcia</h2><p>Reserva tu cita en un minuto o fórmate con Pilar. Si cambias de planes, cancelas y se libera.</p>
<div class="ctas"><a class="pill solid big" href="{L('book')}" data-evt="reserva_click">Reservar mi cita</a>{wabtn('WhatsApp')}</div>
<div class="hslots" id="heroSlots" aria-live="polite"><p>Próximas horas libres</p><div class="days"><a href="{L('book')}" data-evt="reserva_click">Ver horas libres</a></div></div></div>
<div class="hsc-hint" id="hscHint" aria-hidden="true">Desliza<i></i></div>
<div class="hsc-dots" id="hscDots" aria-hidden="true"><b class="on"></b><b></b><b></b><b></b></div>
</div>
</section>

<section class="sec tecs" id="tecnicas"><div class="wrap">
<div class="tecs-head"><h2>Más allá del <em>french de siempre.</em></h2><p>Pilar trabaja tres técnicas profesionales. Elige la tuya o pregúntale cuál le va mejor a tu uña.</p></div>
{''.join(tec_block(i, t) for i, t in enumerate(TECS))}
<ul class="pro">
<li><strong>Formadora certificada</strong><span>Master Aplicador y Future Instructor. Los certificados están en la pared del salón.</span></li>
<li><strong>Tu uña natural, primero</strong><span>Preparación y nivelación antes de cualquier color, para que el trabajo dure.</span></li>
<li><strong>A tu hora, sin esperas</strong><span>Citas puntuales. Llega a tu hora y nadie te hace esperar.</span></li>
<li><strong>Tu próxima cita, lista</strong><span>Antes de irte, Pilar te deja reservada la del mes siguiente.</span></li>
</ul></div></section>

<section class="sec band" id="servicios"><div class="wrap two">
<div class="rv"><h2 style="margin:0 0 16px">Qué te puedes hacer <em>y cuánto tarda.</em></h2>
<p>Elige el servicio y reserva tu cita. Pilar te dice el precio del diseño antes de empezar.</p>
<div class="ctas" style="margin-top:22px"><a class="pill solid" href="{L('book')}" data-evt="reserva_click">Reservar cita</a><a class="ulink" href="{L('svc')}">Ver todos los detalles</a></div></div>
<ul class="svc-list rv"><li><a href="{bk('Manos semipermanente')}"><strong>Manos semipermanente</strong><small data-k="site.precio_manicura">1 h 30, precio al consultar</small></a></li>
<li><a href="{bk('Manos con refuerzo (rubber o builder)')}"><strong>Manos con Base Rubber o builder</strong><small>1 h 30, precio al consultar</small></a></li>
<li><a href="{bk('Extensiones (polygel)')}"><strong>Extensiones Soft Gel o Dual Form</strong><small data-k="site.precio_diseno">Desde 2 h 30, precio al consultar</small></a></li>
<li><a href="{bk('Pies')}"><strong>Pies</strong><small data-k="site.precio_mantenimiento">1 h, tradicional o semipermanente</small></a></li></ul></div></section>

<section class="sec" id="galeria"><div class="wrap"><div class="sec-head"><h2>Elige tu diseño <em>y reserva tu hora.</em></h2><p>Fotos reales de uñas hechas por Pilar. Toca «Quiero este» y tu reserva ya lleva el diseño anotado.</p></div>
<div class="gfil" role="group" aria-label="Filtrar trabajos por técnica">{''.join(f'<button type="button" aria-pressed="{"true" if k=="todo" else "false"}" data-f="{k}">{lab}</button>' for k,lab in GCATS)}</div>
<div class="gal" id="gal">{''.join(f'<figure data-c="{c}">{IM(n,galt(n,nm,c))}<button type="button" class="fav" aria-pressed="false" aria-label="Guardar {nm} en favoritos" data-fav="{nm}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-9.2-8.6C1.3 8.4 3.2 5 6.5 5c2 0 3.6 1.1 4.5 2.6C11.9 6.1 13.5 5 15.5 5 18.8 5 20.7 8.4 19.2 11.4 17 15.6 12 20 12 20z"/></svg></button><figcaption><span class="gt">{GNAME[c]}</span><strong>{nm}</strong><a class="pill" href="{bk(TECSERV[c], nm + " (" + GNAME[c] + ")")}" data-evt="diseno_click">Quiero este</a></figcaption></figure>' for n,nm,c in GALLERY)}</div>
<p class="favbar" id="favBar" hidden aria-live="polite"><span id="favTxt"></span> <a class="pill solid" id="favGo" href="{L('book')}" data-evt="diseno_click">Reservar con mis favoritos</a></p>
<p class="gal-empty" id="galEmpty" hidden>Aún no hay fotos de este estilo aquí. <a href="{IG}" target="_blank" rel="noopener">Mira más en Instagram</a>.</p>
<div class="ctas" style="justify-content:center;margin-top:26px"><a class="pill solid" href="{L('book')}" data-evt="reserva_click">Reservar con otro diseño</a><a class="ulink" href="{IG}" target="_blank" rel="noopener" data-evt="ig_click">Ver más en @catta_nails29</a></div></div></section>

<section class="sec" id="pilar"><div class="wrap about">
<div class="pic rv">{IM('pilar','Pilar Navarrete en su salón Catta Nails 29 de Alcantarilla')}</div>
<div class="rv"><h2 style="margin:0 0 18px">De Colombia a España, <em>hasta tener su propio salón.</em></h2>
<p>Pilar Navarrete pasó de no tener nada a abrir su salón de uñas en Alcantarilla. Se formó como Master Aplicador y como instructora, y hoy, además de atender en el salón, enseña a otras mujeres a vivir de este oficio.</p>
<ul><li>Base Rubber, Soft Gel y Dual Form</li><li>Nail art a mano alzada: flores, mariposas, relieves</li><li>Formación presencial desde cero y de perfeccionamiento</li></ul>
<div class="ctas" style="margin-top:22px"><a class="pill solid" href="{L('book')}" data-evt="reserva_click">Reservar con Pilar</a><a class="ulink" href="{IG}" target="_blank" rel="noopener">Ver su Instagram</a></div></div></div></section>

<section class="band sec"><div class="wrap"><div class="sec-head" style="margin-bottom:10px"><h2>Mi inicio, mi trayectoria, <em>mi carrera.</em></h2><p>La historia de Pilar en tres fotos. Toca cada una y conócela.</p></div></div>
<div class="line-track" id="line"></div><p class="hint">Toca una foto para verla más grande</p></section>

<section class="learn band" aria-label="Formación"><div id="floaters"></div><div class="wrap">
<h2>Aprende<em>estas manos</em></h2><p>Cursos presenciales en Alcantarilla: desde cero o para perfeccionar Gel, Builder, Polygel y Acrílico.</p>
<a class="pill solid" href="{L('form')}">Ver los cursos</a></div></section>

<section class="sec" id="visita"><div class="wrap visit">{IM('salon','Salón Catta Nails 29 en Alcantarilla: mesa de manicura, esmaltes y zona de pedicura')}
<div class="rv"><h2>Un salón propio, <em>hecho con cariño.</em></h2>
<div class="three"><div class="box"><h3>Dónde</h3><p data-k="site.direccion">Alcantarilla, Murcia (España). Te damos la dirección exacta al confirmar tu cita.</p><p class="hor" data-k="site.horario">Lunes a viernes, de 9:00 a 14:00 y de 16:00 a 20:00.</p></div>
<div class="box"><h3>Cómo reservar</h3><p><a href="{L('book')}">Reserva tu cita en línea</a>{' o escríbele por WhatsApp' if WAN else ''}. También en Instagram: @catta_nails29.</p></div>
<div class="box"><h3>Formación</h3><p>Cursos presenciales. <a href="{L('form')}">Rellena el formulario</a> y Pilar te contacta.</p></div></div></div></div></section>

<section class="band sec" id="preguntas"><div class="wrap" style="max-width:860px"><div class="sec-head"><h2>Antes de <em>reservar.</em></h2></div>{faq(home_faq)}</div></section>
</main>
{footer()}
{salon_sticky()}
<div class="modal" id="modal" hidden role="dialog" aria-modal="true" aria-label="Foto ampliada"></div>'''
    t, d = 'Uñas en Alcantarilla: Base Rubber, Soft Gel | Catta Nails 29', 'Salón de uñas de Pilar en Alcantarilla (Murcia): Base Rubber, Soft Gel, Dual Form y nail art a mano. Reserva tu hora libre en un minuto.'
    out['home'] = page('home', t, d, home, ld={"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": DOM + "/#website", "url": DOM + "/", "name": BRAND, "inLanguage": "es-ES"}, ORG,
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in home_faq]}]})

    # ---------------- FORMACIÓN ----------------
    def radio(n, v):
        return f'<label><input type="radio" name="{n}" value="{v}"> {v}</label>'
    def chk(n, v):
        return f'<label><input type="checkbox" name="{n}" value="{v}"> {v}</label>'
    form = f'''<form id="cursoForm" name="curso" method="POST" action="{L('thanks')}" data-netlify="true" netlify-honeypot="bot-field" data-thanks="{L('thanks')}" data-post="/" data-policy="{POLICY_VERSION}" novalidate>
<input type="hidden" name="form-name" value="curso">
<p class="hp" aria-hidden="true"><label>No rellenar este campo <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<div class="progress"><span id="plabel">Paso 1 de 2</span><i><b id="pbar"></b></i></div>
<div class="fmsg bad" id="summary" role="alert" hidden></div>
<div class="fstep" data-step="1">
<div class="field"><label for="nombre">Nombre y apellidos *</label><input type="text" id="nombre" name="nombre" autocomplete="name" required aria-describedby="e-nombre"><p class="err" id="e-nombre" aria-live="polite"></p></div>
<div class="field"><label for="telefono">Tu número de teléfono *</label><input type="tel" id="telefono" name="telefono" autocomplete="tel" inputmode="tel" placeholder="+34 600 000 000" required aria-describedby="e-telefono"><p class="err" id="e-telefono" aria-live="polite"></p></div>
<div class="field"><label for="instagram">Tu Instagram con @ *</label><input type="text" id="instagram" name="instagram" autocomplete="off" autocapitalize="none" placeholder="@tunombre" required aria-describedby="e-instagram"><p class="err" id="e-instagram" aria-live="polite"></p></div>
<div class="actions"><button type="button" class="fbtn" id="next">Continuar</button><small style="color:var(--acad-muted)">2 pasos, 1 minuto. Sin pagos.</small></div>
</div>
<div class="fstep" data-step="2" hidden>
<fieldset class="field"><legend>¿Qué curso te interesa? *</legend><div class="opts" id="cursoOpts"><label><input type="radio" name="curso" value="Inicio en el mundo de las uñas" checked> Inicio en el mundo de las uñas (desde cero)</label><label><input type="radio" name="curso" value="Perfeccionamiento: Gel, Builder Gel, Polygel y Acrílico"> Perfeccionamiento: Gel, Builder, Polygel y Acrílico</label><label><input type="radio" name="curso" value="Aún no lo sé"> Aún no lo sé, que Pilar me oriente</label></div></fieldset>
<fieldset class="field"><legend>¿Para qué quieres aprender? *</legend><div class="opts">{radio('objetivo','Trabajar en un salón')}{radio('objetivo','Montar mi propio negocio')}{radio('objetivo','Mejorar lo que ya hago')}{radio('objetivo','Es un hobby')}</div><p class="err" id="e-objetivo" aria-live="polite"></p></fieldset>
<fieldset class="field"><legend>¿Cuál es tu punto de partida? *</legend><div class="opts" id="exp">{radio('experiencia','Empiezo desde cero')}{radio('experiencia','Ya hago uñas por mi cuenta')}{radio('experiencia','Ya trabajo en el sector')}</div><p class="err" id="e-experiencia" aria-live="polite"></p></fieldset>
<fieldset class="field"><legend>¿Cuándo te gustaría empezar? *</legend><div class="opts">{radio('inicio','Lo antes posible')}{radio('inicio','En 1 a 3 meses')}{radio('inicio','Solo me estoy informando')}</div><p class="err" id="e-inicio" aria-live="polite"></p></fieldset>
<fieldset class="field"><legend>Es 100 % presencial en Alcantarilla. ¿Puedes venir? *</legend><div class="opts">{radio('presencial','Sí, sin problema')}{radio('presencial','Vivo lejos, pero me organizo')}{radio('presencial','No puedo desplazarme')}</div><p class="err" id="e-presencial" aria-live="polite"></p></fieldset>
<fieldset class="field"><legend>Para formarte, ¿cómo lo ves? *</legend><div class="opts">{radio('inversion','Tengo presupuesto para empezar')}{radio('inversion','Depende del precio')}{radio('inversion','Necesitaría facilidades de pago')}</div><p class="err" id="e-inversion" aria-live="polite"></p></fieldset>
<div class="field"><label class="check"><input type="checkbox" id="consentimiento" name="consentimiento" value="si" aria-describedby="e-consentimiento"><span>He leído el <a href="{L('legal')}#privacidad" target="_blank" rel="noopener">aviso de privacidad</a> y acepto que Catta Nails 29 trate mis datos para contactarme sobre el curso. *</span></label><p class="err" id="e-consentimiento" aria-live="polite"></p></div>
<label class="check"><input type="checkbox" name="novedades" value="si"><span>Quiero recibir novedades y fechas de próximos cursos (opcional; puedes retirarlo cuando quieras).</span></label>
<div class="actions"><button type="button" class="fbtn ghost" id="back">Atrás</button><button type="submit" class="fbtn" id="send">Enviar mi solicitud</button></div>
</div></form>
<div class="fb-panel" id="fallback" hidden><h3 id="fbHead" tabindex="-1" style="font-size:30px">No pudimos enviarlo desde aquí</h3>
<p style="margin:0;color:var(--acad-muted)">Tu solicitud no llegó a Pilar todavía. Copia el mensaje y envíaselo por WhatsApp o Instagram, así no pierdes lo que escribiste.</p>
<textarea id="fbText" class="field" style="width:100%;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.28);border-radius:12px;padding:12px;color:var(--acad-fg)" readonly></textarea>
<div class="actions"><button type="button" class="fbtn" id="fbCopy">Copiar mensaje</button>{('<a class="fbtn" style="text-decoration:none;display:inline-flex;align-items:center" href="'+wa('Hola Pilar, quiero solicitar plaza en el curso.')+'" target="_blank" rel="noopener" data-evt="wa_click">Abrir WhatsApp</a>') if WAN else ''}<a class="fbtn" style="text-decoration:none;display:inline-flex;align-items:center" href="{DM}" target="_blank" rel="noopener" data-evt="dm_click">Abrir Instagram</a><button type="button" class="fbtn ghost" id="fbBack">Volver al formulario</button></div>
<div class="fmsg" id="fbOk" role="status" hidden></div></div>
<p class="alt">¿Prefieres el formulario original de Pilar? <a href="{TALLY}" target="_blank" rel="noopener" data-evt="tally_click">Rellénalo en Tally</a>.</p>'''
    formation = f'''{header('form', 'Solicitar plaza', '#solicitar', 'solicitar_click')}
<main id="main">
<section class="dark fhx"><div class="fhx-parts" aria-hidden="true">{''.join(f'<i class="pt pt{k%4}" data-par="{sp}" style="--x:{x}%;--y:{y}%"></i>' for k,(x,y,sp) in enumerate([(48,10,.3),(92,14,-.25),(56,86,.4),(4,92,-.2),(70,48,.35),(40,60,-.3),(86,92,.25),(98,56,-.35)]))}</div><div class="wrap fhero"><div class="fhx-copy">
<h1><span class="w">De</span> <span class="w">cero</span> <span class="w">a</span> <em><span class="w">vivir</span> <span class="w">de</span> <span class="w">tus</span> <span class="w">manos.</span></em></h1>
<p>Aprende con Pilar Navarrete, Master Aplicador y Future Instructor, en su propio salón de Alcantarilla. La misma técnica que sus clientas pagan cada mes, enseñada paso a paso, en grupos pequeños y con certificado al terminar.</p>
<p class="cinfo" data-k="site.curso_info" hidden></p>
<div class="chips"><span>100 % presencial</span><span>Certificado al terminar</span><span>Tu puesto con torno</span><a href="#cursos">Ver los dos cursos</a></div>
<div class="ctas"><a class="pill solid glow" href="#solicitar" data-evt="solicitar_click">Solicitar mi plaza</a><a class="pill" href="{wa('Hola Pilar, quiero información sobre el curso.') if WAN else DM}" target="_blank" rel="noopener" data-evt="{'wa_click' if WAN else 'dm_click'}">Hablar con Pilar</a></div></div>
<div class="fcol"><a class="stamp fstamp" href="#solicitar" data-evt="solicitar_click" aria-label="Solicitar plaza"><svg viewBox="0 0 120 120" aria-hidden="true"><defs><path id="stp2" d="M60 60m-46 0a46 46 0 1 1 92 0a46 46 0 1 1-92 0"/></defs><text><textPath href="#stp2">Formación presencial ✦ Certificado ✦ </textPath></text></svg><b>→</b></a><div class="fc fc1" data-par="-.08">{IM('c3','Dos alumnas practicando en sus puestos durante un curso de Catta Nails 29',prio=True)}</div><div class="fc fc2" data-par=".14">{IM('c6','Alumna con su certificado del curso Inicio en el mundo de las uñas')}</div><div class="fc fc3" data-par="-.2">{IM('c4','Puesto de alumna con torno y manual del curso')}</div></div></div></section>

<section class="sec" id="cursos"><div class="wrap"><div class="sec-head rv"><h2>Dos cursos, <em>según dónde estés hoy.</em></h2><p>Fechas, duración y precio te los confirma Pilar cuando te contacte.</p></div>
<div class="courses"><article class="course rv">{IM('c5','Alumna recién graduada del curso Inicio en el mundo de las uñas junto a Pilar')}<div><h3>Inicio en el mundo de las uñas</h3><p class="tec-who">Para empezar desde cero.</p><p>Del miedo a la primera clienta: preparación de la uña, herramientas, higiene y tus primeros trabajos completos, con Pilar corrigiendo tu mano en cada paso.</p><a class="pill solid" href="#solicitar" data-curso="Inicio en el mundo de las uñas" data-evt="solicitar_click">Quiero este curso</a></div></article><article class="course rv">{IM('c1','Alumna con su certificado de Perfeccionamiento en Gel, Builder Gel, Polygel y Acrílico')}<div><h3>Perfeccionamiento</h3><p class="tec-who">Para quien ya hace uñas y quiere subir de nivel.</p><p>Gel, Builder Gel, Polygel y Acrílico: estructura, formas y acabados que aguantan, con la técnica que Pilar usa cada día en el salón.</p><a class="pill solid" href="#solicitar" data-curso="Perfeccionamiento: Gel, Builder Gel, Polygel y Acrílico" data-evt="solicitar_click">Quiero este curso</a></div></article></div></div></section>

<section class="band hrz" id="clases"><div class="hrz-pin"><div class="wrap hrz-head"><h2>Así son <em>las clases.</em></h2><p>Fotos reales de los cursos en el salón de Pilar. Sigue bajando.</p></div>
<div class="hrz-track">{''.join(f'<figure class="hrz-card">{IM(n,a)}<figcaption>{c}</figcaption></figure>' for n,a,c in [('c7','Aula de formación: mesa con dos puestos, tornos, manuales del curso y aro de luz','Tu puesto, tu torno y tu manual'),('c3','Dos alumnas practicando en sus puestos','Práctica real desde el primer día'),('c9','Pilar preparando el contenido de una clase','Cada clase, preparada por Pilar'),('c8','Certificados de Perfeccionamiento listos para entregar','Certificado al terminar'),('c2','Alumna con su certificado de Perfeccionamiento junto a Pilar','Perfeccionamiento'),('c5','Alumna recién graduada del curso Inicio en el mundo de las uñas','Inicio en el mundo de las uñas')])}</div>
<div class="wrap"><div class="hrz-bar"><i id="hrzBar"></i></div></div></div></section>

<section class="sec"><div class="wrap"><div class="sec-head rv"><span class="eyebrow">Para quién es</span><h2>Esto es para ti <em>si quieres…</em></h2></div>
<div class="for rv"><div><h3>Empezar aunque nunca hayas cogido una lima</h3><p>No necesitas experiencia: necesitas ganas. Empiezas por la base y sales haciendo trabajos completos, de los que una clienta paga.</p></div>
<div><h3>Un oficio que se pide de verdad</h3><p>Base Rubber, Soft Gel, Dual Form, Polygel: aprendes lo que hoy reservan las clientas, con alguien que lo trabaja cada día en su salón.</p></div>
<div><h3>Decidir tú cómo y cuándo trabajas</h3><p>En un salón, en tu propio local o atendiendo a tus clientas: el oficio te da opciones, y con ellas, la libertad de elegir tu camino.</p></div></div></div></section>

<section class="band sec"><div class="wrap about">
<div class="pic rv">{IM('pilar2','Pilar Navarrete, formadora, con su certificado de Future Instructor detrás')}</div>
<div class="rv"><span class="eyebrow">Quién te enseña</span><h2 style="margin:0 0 18px">Aprende de quien <em>ya lo hizo.</em></h2>
<p>Pilar llegó de Colombia a España sin nada y hoy tiene su propio salón en Alcantarilla, con clientas que reservan el mes siguiente antes de salir por la puerta. No te enseña teoría de libro: te enseña exactamente lo que a ella le funcionó.</p>
<ul><li>Certificada como Master Aplicador y como Future Instructor</li><li>Trabaja cada día lo que enseña: Base Rubber, Soft Gel y Dual Form</li><li>Clases presenciales, en grupo pequeño, corrigiendo tu mano en directo</li></ul></div></div></section>

<section class="sec"><div class="wrap"><div class="sec-head rv"><span class="eyebrow">Cómo entrar al curso</span><h2>Tres pasos, <em>sin compromiso.</em></h2><p>Fechas, duración y precio te los confirma Pilar cuando te contacte.</p></div>
<ol class="steps rv" style="padding:0;margin:0"><li><h3>Rellena el formulario</h3><p>Son pocos datos y casi todo se responde con un toque. Tardas un minuto.</p></li>
<li><h3>Pilar te conoce</h3><p>Tus respuestas le ayudan a saber si este curso es para ti y a prepararse para hablar contigo.</p></li>
<li><h3>Empiezas tu camino</h3><p>Llegas a tu puesto, coges el torno y Pilar te acompaña hasta que tu trabajo hable por ti.</p></li></ol></div></section>

<section class="band sec" style="padding-block:60px"><div class="wrap"><div class="strip rv">{''.join(IM(n,TEC_ALT[n]) for n in ['df2','br1','sg2','df3'])}</div>
<p class="hint" style="padding-top:14px">Esto es lo que vas a aprender a hacer: trabajos de Pilar en el salón.</p></div></section>

<section class="dark formsec" id="solicitar"><div class="wrap formgrid">
<div class="side rv"><span class="eyebrow" style="color:var(--acad-muted)">Solicita tu plaza</span><h2 style="margin:0 0 16px">Tu primer paso <em>cabe en un minuto.</em></h2>
<p>Cinco preguntas rápidas le ayudan a Pilar a saber si el curso es para ti y a prepararse para hablar contigo.</p>
<ul><li>Tardas un minuto: casi todo se responde con un toque</li><li>Pilar revisa tu solicitud y te contacta</li><li>Sin pagos en este paso</li></ul></div>
<div class="fcard rv">{form}</div></div></section>

<section class="sec" id="comunidad"><div class="wrap"><div class="sec-head"><span class="eyebrow">Comunidad Catta Nails</span><h2>No aprendes sola: <em>aquí nos apoyamos.</em></h2><p>Aunque todavía no te apuntes, puedes ir entrando: mira cómo trabaja Pilar, practica y comparte lo que haces.</p></div>
<div class="three comm"><div class="box"><h3>Mira el día a día</h3><p>En Instagram Pilar enseña sus trabajos. Síguela y pregúntale lo que quieras.</p><a class="pill" href="{IG}" target="_blank" rel="noopener" data-evt="ig_click">Seguir a @catta_nails29</a></div>
<div class="box"><h3>Enseña tus prácticas</h3><p>Sube tus uñas a Instagram y etiqueta a <b>@catta_nails29</b>. Así te ve Pilar y te ven otras chicas que también están empezando.</p><a class="pill" href="{DM}" target="_blank" rel="noopener" data-evt="dm_click">Enviar mi práctica a Pilar</a></div>
<div class="box"><h3>Trae a una amiga</h3><p>Empezar acompañada es más fácil. Pásale esta página a quien también quiera aprender.</p><button type="button" class="pill" id="shareBtn" data-text="Mira este curso de uñas desde cero en Alcantarilla">Compartir el curso</button><span class="hint-c" id="shareOk" role="status"></span></div></div>
{('<div class="wall"><h3>Alumnas que ya tienen su certificado</h3><div class="wall-g">'+''.join(f'<figure>{IM(n,"Alumna graduada del curso "+cu+" con Pilar")}<figcaption><span>{cu}</span></figcaption></figure>' for n,cu in ALUMNAS)+'</div></div>') if ALUMNAS else ''}
<div class="dark listcard"><div><span class="eyebrow" style="color:var(--acad-muted)">Lista de próximas fechas</span><h3>¿Aún no es tu momento? <em>Te avisamos del próximo grupo.</em></h3><p>Déjale tu contacto a Pilar y serás de las primeras en saber cuándo abre plazas. Sin compromiso y te borras cuando quieras.</p></div>
<form id="listaForm" name="lista" method="POST" action="{L('thanks')}" data-netlify="true" netlify-honeypot="bot-field" data-post="/" data-policy="{POLICY_VERSION}" novalidate>
<input type="hidden" name="form-name" value="lista"><p class="hp" aria-hidden="true"><label>No rellenar este campo <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<div class="field"><label for="lnombre">Tu nombre *</label><input type="text" id="lnombre" name="nombre" autocomplete="given-name" required aria-describedby="e-lnombre"><p class="err" id="e-lnombre" aria-live="polite"></p></div>
<div class="field"><label for="lcontacto">Tu WhatsApp o tu Instagram *</label><input type="text" id="lcontacto" name="contacto" autocapitalize="none" placeholder="+34 600 000 000 o @tunombre" required aria-describedby="e-lcontacto"><p class="err" id="e-lcontacto" aria-live="polite"></p></div>
<div class="field"><label class="check"><input type="checkbox" id="lconsent" name="consentimiento" value="si" aria-describedby="e-lconsent"><span>Acepto que Catta Nails 29 me avise de próximas fechas del curso, según el <a href="{L('legal')}#privacidad" target="_blank" rel="noopener">aviso de privacidad</a>. *</span></label><p class="err" id="e-lconsent" aria-live="polite"></p></div>
<div class="actions"><button type="submit" class="fbtn" id="lsend">Avisadme</button></div>
<div class="fmsg" id="lmsg" role="status" hidden></div></form></div>
</div></section>

<section class="sec" id="preguntas"><div class="wrap" style="max-width:860px"><div class="sec-head"><span class="eyebrow">Preguntas</span><h2>Antes de <em>solicitar tu plaza.</em></h2></div>
{faq([('¿Necesito experiencia para el curso?','Para Inicio en el mundo de las uñas, no: está pensado para empezar desde cero. El curso de Perfeccionamiento es para quien ya hace uñas.'),
('¿Qué se aprende en Perfeccionamiento?','Gel, Builder Gel, Polygel y Acrílico: estructura, formas y acabados que duran, con la técnica que Pilar usa en el salón.'),
('¿Dan certificado?','Sí. Al terminar recibes tu certificado firmado por Pilar Navarrete, formadora.'),
('¿La formación es presencial?','Sí, es 100 % presencial en Alcantarilla (Murcia).'),
('¿Cuánto tarda el formulario y qué piden?','Un minuto. Piden tu nombre y apellidos, tu teléfono y tu Instagram con @. Después, cinco preguntas de un toque: para qué quieres aprender, tu punto de partida, cuándo empezar, si puedes venir y cómo ves la inversión.'),
('¿Cuándo empieza, cuánto dura y cuánto cuesta?','Pilar te confirma fechas, duración y precio cuando te contacte, según el grupo que se esté formando.'),
('¿Es solo para mujeres?','El curso está pensado para mujeres que quieren empezar en el mundo de las uñas. Si tienes dudas, escribe a Pilar por Instagram.')])}</div></section>
</main>
{footer()}
{sticky(('Solicitar plaza', '#solicitar', 'solicitar_click'), ('WhatsApp', wa('Hola Pilar, quiero información sobre el curso.'), 'wa_click') if WAN else ('Instagram', DM, 'dm_click'))}'''
    t, d = 'Cursos de uñas en Alcantarilla | Catta Nails 29', 'Curso de uñas desde cero y Perfeccionamiento en Gel, Builder, Polygel y Acrílico con Pilar en Alcantarilla. Presencial y con certificado.'
    COURSE = lambda n, dsc, img: {"@type": "Course", "name": n, "description": dsc, "image": DOM + "/img/" + img + ".webp",
         "provider": {"@type": "Organization", "name": BRAND, "sameAs": IG, "url": DOM + "/"}, "inLanguage": "es-ES", "educationalCredentialAwarded": "Certificado de finalización",
         "instructor": {"@type": "Person", "name": "Pilar Navarrete"},
         "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "onsite", "location": {"@type": "Place", "address": {"@type": "PostalAddress", "addressLocality": "Alcantarilla", "addressRegion": "Región de Murcia", "addressCountry": "ES"}}}}
    out['form'] = page('form', t, d, formation, ld={"@context": "https://schema.org", "@graph": [
        COURSE("Inicio en el mundo de las uñas", "Curso presencial de uñas para empezar desde cero en Alcantarilla (Murcia), con certificado.", "c5"),
        COURSE("Perfeccionamiento: Gel, Builder Gel, Polygel y Acrílico", "Curso presencial para técnicas de uñas que quieren perfeccionar Gel, Builder Gel, Polygel y Acrílico.", "c1"),
        crumb([('Inicio', '/'), ('Formación', '/formacion')])]})

    # ---------------- SERVICIO LOCAL ----------------
    svc = f'''{header('svc')}
<main id="main"><div class="wrap"><nav class="crumbs" aria-label="Ruta"><a href="{L('home')}">Inicio</a> › <span>Uñas en Alcantarilla</span></nav>
<section class="shead"><div><h1>Uñas en Alcantarilla, <em>hechas a mano.</em></h1>
<p>Base Rubber, Soft Gel, Dual Form y nail art a mano alzada en el salón de Pilar. Reserva tu cita en un minuto.</p>
<div class="ctas"><a class="pill solid glow" href="{L('book')}" data-evt="reserva_click">Reservar cita</a>{wabtn()}<a class="pill" href="{L('form')}">Ver el curso</a></div></div>
<div class="arch" style="justify-self:center">{IM('df2',TEC_ALT['df2'],prio=True)}</div></section></div>

<section class="band sec"><div class="wrap"><div class="sec-head rv"><span class="eyebrow">Qué hacemos</span><h2>Servicios <em>del salón.</em></h2><p>El precio depende del diseño. Pilar te lo dice antes de confirmar tu cita.</p></div>
<div class="svc3 rv"><div class="box" id="manicura"><h3>Manos</h3><p>Semipermanente o con refuerzo de Base Rubber o builder sobre tu uña natural. Con diseño a mano alzada si quieres: french, flores, mariposas, relieves, pan de oro.</p><span class="price">1 h 30, precio al consultar</span><a class="ulink" href="{bk('Manos con refuerzo (rubber o builder)')}">Reservar manos</a></div>
<div class="box" id="diseno"><h3>Extensiones</h3><p>Soft Gel o Dual Form con polygel para alargar y dar forma a tu uña: almendra, cuadrada o bailarina, también con diseño.</p><span class="price">Desde 2 h 30, precio al consultar</span><a class="ulink" href="{bk('Extensiones (polygel)')}">Reservar extensiones</a></div>
<div class="box" id="mantenimiento"><h3>Pies</h3><p>Pedicura tradicional o semipermanente, con el mismo cuidado y acabado que en manos.</p><span class="price">1 h, precio al consultar</span><a class="ulink" href="{bk('Pies')}">Reservar pies</a></div></div>
<p class="punt rv">Pilar trabaja con horarios justos para que nadie espere: llega a tu hora. Si llegas tarde puede que no pueda atenderte, para no retrasar a la siguiente clienta.</p></div></section>

<section class="sec"><div class="wrap"><div class="sec-head rv"><span class="eyebrow">Cómo reservar</span><h2>Tu cita en <em>tres pasos.</em></h2></div>
<ol class="steps rv" style="padding:0;margin:0"><li><h3>Elige servicio y día</h3><p>Indica qué quieres hacerte y qué día te viene bien.</p></li><li><h3>Elige tu hora</h3><p>Ves las horas libres y reservas la que prefieras. Pilar te cuenta el precio exacto del diseño.</p></li><li><h3>Ven al salón, puntual</h3><p>Pilar te recuerda la cita el día antes para que confirmes. Llega a tu hora: así nadie espera.</p></li></ol>
<p style="text-align:center;margin-top:28px"><a class="pill solid" href="{L('book')}" data-evt="reserva_click">Reservar cita</a></p></div></section>

<section class="band sec" style="padding-block:60px"><div class="wrap"><div class="strip rv">{''.join(IM(n,TEC_ALT[n]) for n in ['br3','sg3','df3','br2'])}</div></div></section>

<section class="sec" id="preguntas"><div class="wrap" style="max-width:860px"><div class="sec-head"><span class="eyebrow">Preguntas</span><h2>Sobre tu <em>cita.</em></h2></div>
{faq([*TEC_FAQ,('¿Dónde está el salón?','En Alcantarilla, Murcia (España). Pilar te da la dirección exacta al confirmar tu cita.'),
('¿Cuánto cuesta?','Depende del diseño. Pilar te da el precio antes de confirmar.'),
('¿Puedo llevar una foto de referencia?','Sí. Cuéntalo en la reserva y envíala a Pilar cuando te confirme, para que te diga si puede hacerla y cómo.'),
('¿Cómo reservo?',f'Desde la <a href="{L("book")}">página de reservas</a>. Eliges servicio, día y hora libre, y puedes cancelar o cambiar tu cita en línea.'),
('¿También dan cursos?',f'Sí. Pilar da formación presencial desde cero y de perfeccionamiento: <a href="{L("form")}">mira los cursos</a>.')])}</div></section>
</main>
{footer()}
{salon_sticky()}'''
    t, d = 'Manicura en Alcantarilla: Soft Gel y Dual Form | Catta Nails', 'Manicura, Base Rubber, extensiones Soft Gel y Dual Form y pedicura en Alcantarilla, Murcia. Precios al consultar y reserva en línea con Pilar.'
    out['svc'] = page('svc', t, d, svc, ld={"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": "Manicura y uñas con diseño a mano alzada", "provider": {"@id": DOM + "/#salon"}, "areaServed": {"@type": "City", "name": "Alcantarilla"}},
        crumb([('Inicio', '/'), ('Uñas en Alcantarilla', '/unas-alcantarilla')])]})


    # ---------------- RESERVAR (SALÓN) ----------------
    SERV = ['Manos semipermanente', 'Manos con refuerzo (rubber o builder)', 'Extensiones (polygel)', 'Pies']  # mismos nombres que en la agenda (panel)
    bform = f"""<form id="reservaForm" name="reserva" method="POST" action="{L('bookok')}" data-netlify="true" netlify-honeypot="bot-field" data-thanks="{L('bookok')}" data-post="/" data-policy="{POLICY_VERSION}" novalidate>
<input type="hidden" name="form-name" value="reserva"><input type="hidden" name="codigo" id="rcodigo" value=""><input type="hidden" name="hora_reservada" id="rhora" value="">
<p class="hp" aria-hidden="true"><label>No rellenar este campo <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
<div class="progress"><span id="rplabel">Paso 1 de 2</span><i><b id="rpbar"></b></i></div>
<div class="fmsg bad" id="rsummary" role="alert" hidden></div>
<div class="fstep" data-rstep="1">
<fieldset class="field"><legend>¿Qué te gustaría hacerte? *</legend><div class="opts" id="svcOpts">{''.join(radio('servicio', n) for n in SERV)}</div><p class="err" id="e-servicio" aria-live="polite"></p></fieldset>
<div class="field"><label for="fecha">¿Qué día te viene bien? *</label><div class="days" id="dayChips" role="group" aria-label="Días próximos"></div><label class="other-day" for="fecha">Otro día:</label><input type="date" id="fecha" name="fecha" required aria-describedby="e-fecha"><p class="err" id="e-fecha" aria-live="polite"></p></div>
<fieldset class="field" id="horaBox"><legend>Elige tu hora *</legend><div class="opts" id="slots" aria-live="polite"><span class="hint-s" id="slotsMsg">Elige servicio y día para ver las horas libres.</span></div><p class="err" id="e-hora" aria-live="polite"></p><div class="nextfree" id="nextFree" hidden></div></fieldset>
<fieldset class="field" id="franjaBox" hidden><legend>¿A qué hora del día? *</legend><p class="hint-s">Ahora mismo no podemos mostrar las horas libres. Dinos tu preferencia y Pilar te confirma la hora.</p><div class="opts">{radio('franja','Mañana')}{radio('franja','Tarde')}{radio('franja','Me da igual')}</div><p class="err" id="e-franja" aria-live="polite"></p></fieldset>
<div class="field"><label for="nota">¿Qué diseño tienes en mente? <small>(opcional)</small></label><textarea id="nota" name="nota" maxlength="400" placeholder="Ej.: french con flores. Si tienes una foto, se la envías a Pilar cuando te confirme."></textarea></div>
<div class="actions"><button type="button" class="fbtn" id="rnext">Continuar</button><small style="color:var(--acad-muted)">2 pasos, 1 minuto. Sin pagos.</small></div>
<p class="waalt">¿No te cuadra ninguna hora? <a id="waAlt" data-wa="{WAN}" href="{wa('Hola Pilar, quiero reservar una cita y no encuentro hora en la web.') if WAN else DM}" target="_blank" rel="noopener" data-evt="wa_click">Escríbele a Pilar y te busca hueco</a>.</p>
</div>
<div class="fstep" data-rstep="2" hidden>
<div class="sumline" id="rsum"></div>
<div class="field"><label for="rnombre">Tu nombre *</label><input type="text" id="rnombre" name="nombre" autocomplete="name" required aria-describedby="e-rnombre"><p class="err" id="e-rnombre" aria-live="polite"></p></div>
<div class="field"><label for="rtelefono">Tu teléfono (mejor si tiene WhatsApp) *</label><input type="tel" id="rtelefono" name="telefono" autocomplete="tel" inputmode="tel" placeholder="+34 600 000 000" required aria-describedby="e-rtelefono"><p class="err" id="e-rtelefono" aria-live="polite"></p></div>
<fieldset class="field"><legend>¿Has venido antes al salón? <small>(opcional)</small></legend><div class="opts">{radio('cliente','Es mi primera vez')}{radio('cliente','Ya soy clienta')}</div></fieldset>
<div class="field"><label class="check"><input type="checkbox" id="rconsentimiento" name="consentimiento" value="si" aria-describedby="e-rconsentimiento"><span>He leído el <a href="{L('legal')}#privacidad" target="_blank" rel="noopener">aviso de privacidad</a> y acepto que Catta Nails 29 trate mis datos para gestionar mi cita. *</span></label><p class="err" id="e-rconsentimiento" aria-live="polite"></p></div>
<p class="hint-s punt2">Llega puntual: Pilar trabaja con horarios justos y, si llegas tarde, puede que no pueda atenderte. Te recordará la cita el día antes.</p>
<div class="actions"><button type="button" class="fbtn ghost" id="rback">Atrás</button><button type="submit" class="fbtn" id="rsend">Reservar mi hora</button></div>
</div></form>
<div class="fb-panel" id="rfallback" hidden><h3 id="rfbHead" tabindex="-1" style="font-size:30px">No pudimos enviarla desde aquí</h3>
<p style="margin:0;color:var(--acad-muted)">Tu reserva no se completó. Copia el mensaje y envíaselo por WhatsApp o Instagram, así no pierdes lo que escribiste.</p>
<textarea id="rfbText" class="field" style="width:100%;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.28);border-radius:12px;padding:12px;color:var(--acad-fg)" readonly></textarea>
<div class="actions"><button type="button" class="fbtn" id="rfbCopy">Copiar mensaje</button>{('<a class="fbtn" style="text-decoration:none;display:inline-flex;align-items:center" href="'+wa('Hola Pilar, quiero reservar una cita.')+'" target="_blank" rel="noopener" data-evt="wa_click">Abrir WhatsApp</a>') if WAN else ''}<a class="fbtn" style="text-decoration:none;display:inline-flex;align-items:center" href="{DM}" target="_blank" rel="noopener" data-evt="dm_click">Abrir Instagram</a><button type="button" class="fbtn ghost" id="rfbBack">Volver al formulario</button></div>
<div class="fmsg" id="rfbOk" role="status" hidden></div></div>"""
    booking = f"""{header('home', 'Ver curso', L('form'), 'curso_click')}
<main id="main"><div class="wrap"><nav class="crumbs" aria-label="Ruta"><a href="{L('home')}">Inicio</a> › <span>Reservar cita</span></nav></div>
<section class="dark formsec" style="padding-top:36px"><div class="wrap formgrid">
<div class="side"><span class="eyebrow" style="color:var(--acad-muted)">Salón · Alcantarilla, Murcia</span><h1 style="margin:12px 0 16px;font-size:clamp(38px,5vw,64px)">Reserva tu cita <em>con Pilar.</em></h1>
<p>Elige el servicio, el día y una hora libre. Tu hora queda reservada al momento y, si te surge algo, puedes cancelarla tú mismo y la hora se libera.</p>
<ul><li>Horas libres en tiempo real</li><li>Un minuto, sin pagos</li><li>Cancela o cambia tu cita en línea</li></ul>
<div class="ctas" style="margin-top:20px">{wabtn('Prefiero escribir por WhatsApp')}<a class="pill" href="{L('svc')}">Ver servicios</a></div></div>
<div class="fcard">{bform}</div></div></section>
<section class="sec" id="preguntas"><div class="wrap" style="max-width:860px"><div class="sec-head"><span class="eyebrow">Preguntas</span><h2>Sobre tu <em>reserva.</em></h2></div>
{faq([('¿Mi cita queda confirmada al reservar?','Sí: la hora que eliges queda reservada al momento y nadie más puede cogerla. Recibes un código y un enlace para gestionarla.'),
('¿Cómo cancelo o cambio mi cita?','Con el enlace que ves al reservar (o el de tu código). Si cancelas con tiempo, la hora se libera al instante. Para cambiarla, cancela y reserva otra hora.'),
('¿Hasta cuándo puedo cancelar?','Hasta 4 horas antes de la cita. Después, escribe a Pilar directamente.'),
('¿Cuánto cuesta?','Depende del diseño. Pilar te da el precio antes o al empezar tu cita.'),
('¿Dónde está el salón?','En Alcantarilla, Murcia (España). Pilar te da la dirección exacta.'),
('¿También dan cursos?',f'Sí, formación presencial para empezar desde cero: <a href="{L("form")}">mira el curso</a>.')])}</div></section>
</main>
{footer()}"""
    t, d = 'Reservar cita de uñas en Alcantarilla | Catta Nails 29', 'Reserva tu hora de uñas con Pilar en Alcantarilla, Murcia: horas libres en tiempo real y cancelación en línea, sin llamadas.'
    out['book'] = page('book', t, d, booking, ld={"@context": "https://schema.org", "@graph": [crumb([('Inicio', '/'), ('Reservar cita', '/reservar')])]})

    bok = f"""{header('home', 'Ver curso', L('form'), 'curso_click')}
<main id="main"><div class="wrap center"><div id="okWrap"><svg class="tick" viewBox="0 0 56 56" aria-hidden="true"><circle cx="28" cy="28" r="26.5"/><path d="M16 29l8 8 16-17"/></svg><span class="eyebrow" id="okEye">Solicitud recibida</span><h1 style="margin-top:12px" id="okH">Listo. <em>Pilar te confirmará la hora.</em></h1>
<p id="okMsg">Tu solicitud de cita ya está con Pilar. Todavía no es una cita confirmada: ella te escribirá con la hora exacta.</p>
<p id="okDet" style="font-size:18px;font-weight:600" hidden></p>
<p id="okCode" style="font-size:15px;color:var(--muted)" hidden>Tu código: <b id="okCodeV"></b></p>
{('<div class="wastep"><p><b>Último paso:</b> envía tu reserva a Pilar por WhatsApp. El mensaje ya va escrito, solo dale a enviar.</p><a class="pill wa solid big" id="okWa" href="'+wa('Hola Pilar, acabo de reservar una cita en la web.')+'" target="_blank" rel="noopener" data-evt="wa_aviso_reserva">'+WAI+'Enviar mi reserva a Pilar</a></div>') if WAN else ''}
<div class="ctas" style="justify-content:center"><a class="pill" id="okCard" href="{L('card')}" hidden>Ver mi tarjeta de sellos</a><a class="pill solid" id="okManage" href="{L('manage')}" hidden>Cambiar o cancelar mi cita</a><a class="pill" id="okIcs" href="#" hidden>Añadir al calendario</a><a class="pill" href="{DM}" target="_blank" rel="noopener" data-evt="dm_click">Escribir por Instagram</a><a class="pill" href="{L('home')}">Volver al inicio</a></div></div></div></main>
{footer()}"""
    out['bookok'] = page('bookok', 'Reserva recibida | Catta Nails 29', 'Tu reserva de cita en Catta Nails 29: consulta la hora, añádela a tu calendario o cancélala.', bok, noindex=True)

    mng = f"""{header('home', 'Reservar cita')}
<main id="main"><div class="wrap center"><div id="mgWrap" style="max-width:560px">
<span class="eyebrow">Tu cita</span><h1 style="margin-top:12px" id="mgH">Cargando <em>tu cita…</em></h1>
<p id="mgMsg" role="status"></p>
<p id="mgDet" style="font-size:18px;font-weight:600" hidden></p>
<div class="ctas" style="justify-content:center;margin-top:18px">
<button type="button" class="pill solid" id="mgCancel" hidden>Cancelar mi cita</button>
<span id="mgConfirm" hidden style="display:none;gap:10px;align-items:center;flex-wrap:wrap;justify-content:center"><span>¿Seguro que quieres cancelarla?</span><button type="button" class="pill solid" id="mgYes">Sí, cancelar</button><button type="button" class="pill" id="mgNo">No, mantenerla</button></span>
<a class="pill solid" id="mgBook" href="{L('book')}" hidden>Reservar otra hora</a>
{('<a class="pill wa" id="mgWa" href="'+wa('Hola Pilar, necesito cambiar mi cita.')+'" target="_blank" rel="noopener" data-evt="wa_click" hidden>Escribir a Pilar por WhatsApp</a>') if WAN else ''}
<a class="pill" id="mgIg" href="{DM}" target="_blank" rel="noopener" data-evt="dm_click" hidden>Escribir por Instagram</a></div></div></div></main>
{footer()}"""
    card = f"""{header('home')}
<main id="main"><div class="wrap center"><div id="cardWrap" class="cardpage" aria-live="polite"><h1>Cargando <em>tu tarjeta…</em></h1></div>
<p class="hint" style="text-align:center;margin-top:28px">Cada cita suma un sello. ¿Dudas? <a href="{wa('Hola Pilar, tengo una pregunta sobre mi tarjeta Catta.') if WAN else DM}" target="_blank" rel="noopener">Escríbele a Pilar</a>.</p></div></main>
{footer()}"""
    out['card'] = page('card', 'Mi tarjeta de sellos | Catta Nails 29', 'Tu tarjeta de sellos de Catta Nails 29: cada cita suma un sello y cada amiga que viene con tu enlace, también.', card, noindex=True)
    out['manage'] = page('manage', 'Gestionar mi cita | Catta Nails 29', 'Consulta, cancela o cambia tu cita en Catta Nails 29. Al cancelar, la hora queda libre para otra clienta.', mng, noindex=True)

    # ---------------- LEGAL ----------------
    P = lambda s: f'<span class="ph">[{s}]</span>'
    legal = f'''{header('home')}
<main id="main"><div class="wrap"><article class="legal">
<h1>Aviso legal, privacidad y cookies</h1>
<p class="draft"><b>Borrador pendiente de revisión legal.</b> Los textos marcados como <span class="ph">[DATO_REAL]</span> los completa el titular del negocio. Versión {POLICY_VERSION}.</p>
<h2 id="aviso-legal">Aviso legal</h2>
<p>En cumplimiento de la Ley 34/2002 (LSSI-CE), se informa de que este sitio web es titularidad de {P('NOMBRE_O_RAZON_SOCIAL')}, con NIF/CIF {P('NIF')}, domicilio en {P('DIRECCION_POSTAL')} y correo de contacto {P('CORREO_CONTACTO')}. Datos registrales, si aplican: {P('DATOS_REGISTRALES')}.</p>
<p>Los contenidos, textos e imágenes de este sitio pertenecen a sus titulares y no pueden reproducirse sin permiso.</p>
<h2 id="privacidad">Aviso de privacidad</h2>
<h3>Responsable del tratamiento</h3><p>{P('NOMBRE_O_RAZON_SOCIAL')} · NIF/CIF {P('NIF')} · {P('DIRECCION_POSTAL')} · {P('CORREO_PRIVACIDAD')}.</p>
<h3>Qué datos recogemos y para qué</h3>
<p>Con el formulario de cursos recogemos tu nombre y apellidos, teléfono, usuario de Instagram, tu objetivo, punto de partida, cuándo quieres empezar, si puedes asistir presencialmente y cómo ves la inversión. Con el formulario de reserva de citas recogemos tu nombre, teléfono, el servicio, el día y la franja que prefieres y, si lo escribes, una nota sobre el diseño. Los usamos para <b>gestionar tu solicitud de plaza o de cita y contactarte</b>. En el curso, además, usamos tus respuestas para priorizar a quién llamar primero (no se toman decisiones automatizadas sobre ti). Si marcas la casilla opcional, también para enviarte novedades y fechas de próximos cursos.</p>
<p><b>Asistente de chat.</b> Si escribes en «¿Te ayudo?», tu mensaje se envía a un asistente automático (Gemini, de Google) para responderte y, si lo pides, para dejar tu cita en la agenda con el nombre y el teléfono que indiques. No escribas datos de salud ni otros datos sensibles en el chat; para eso, habla directamente con Pilar.</p>
<p><b>Analítica.</b> Solo si aceptas las cookies de analítica, Google Analytics registra de forma estadística cómo se usa la web (páginas vistas, dispositivo, ciudad aproximada y botones pulsados). No lo usamos para publicidad ni para identificarte.</p>
<h3>Base legal</h3><p>Tu consentimiento (art. 6.1.a RGPD) y la aplicación de medidas precontractuales a petición tuya (art. 6.1.b). La analítica se basa solo en tu consentimiento (art. 22.2 LSSI-CE y art. 6.1.a RGPD). Puedes retirar tu consentimiento en cualquier momento escribiendo a {P('CORREO_PRIVACIDAD')} y, para las cookies, en <a href="#cookies" data-cookies>Configurar cookies</a>.</p>
<h3>Destinatarios</h3><p>No vendemos ni cedemos tus datos. Los tratan, por cuenta nuestra, estos proveedores: Netlify (alojamiento de la web y formularios), Supabase (agenda de citas y tarjeta de sellos), Google (asistente de chat Gemini y, si aceptas, Google Analytics). Si decides escribir por Instagram o WhatsApp, ese mensaje lo gestiona Meta con su propia política.</p>
<h3>Transferencias internacionales</h3><p>Algunos de estos proveedores son empresas de Estados Unidos o pueden tratar datos allí. Se hace con las garantías del RGPD: el Marco de Privacidad de Datos UE-EE. UU. o las cláusulas contractuales tipo de la Comisión Europea. {P('CONFIRMAR_REGION_DE_SUPABASE')}</p>
<h3>Conservación</h3><p>Conservamos tus datos durante {P('PLAZO_DE_CONSERVACION')} o hasta que retires tu consentimiento. Los datos de Google Analytics se conservan {P('PLAZO_RETENCION_GOOGLE_ANALYTICS')} (como máximo 14 meses).</p>
<h3>Tus derechos</h3><p>Puedes ejercer tus derechos de acceso, rectificación, supresión, oposición, limitación y portabilidad escribiendo a {P('CORREO_PRIVACIDAD')}. Si crees que no hemos tratado tus datos correctamente, puedes reclamar ante la Agencia Española de Protección de Datos (aepd.es).</p>
<h2 id="cookies">Política de cookies</h2>
<p>Las cookies son pequeños archivos que una web guarda en tu navegador. Usamos también el almacenamiento local del navegador, que funciona de forma parecida. Esta política explica cuáles usamos, para qué y cómo decidir sobre ellas (art. 22.2 de la LSSI-CE y Guía sobre el uso de las cookies de la AEPD).</p>
<h3>Técnicas y necesarias (no piden permiso)</h3>
<p>Son necesarias para que la web funcione o para recordar lo que tú eliges. Son propias, no se comparten con nadie y no sirven para seguirte.</p>
<div class="tblw"><table><thead><tr><th>Nombre</th><th>Para qué</th><th>Duración</th></tr></thead><tbody>
<tr><td>catta-theme</td><td>Recordar si prefieres el tema claro u oscuro.</td><td>Hasta que la borres</td></tr>
<tr><td>catta-consent</td><td>Recordar si aceptaste o rechazaste la analítica, y cuándo.</td><td>24 meses; después te volvemos a preguntar</td></tr>
<tr><td>catta-favs</td><td>Guardar los diseños que marcas con el corazón.</td><td>Hasta que la borres</td></tr>
<tr><td>catta-ref, catta-card, catta-last, catta-curso, catta-nudge</td><td>Recordar durante tu visita el enlace de una amiga, tu tarjeta de sellos, tu última reserva o solicitud y si ya viste el aviso del chat.</td><td>Hasta que cierras la pestaña</td></tr>
<tr><td>catta-chat-v1</td><td>Mantener la conversación del asistente de chat mientras navegas.</td><td>Hasta que cierras la pestaña</td></tr>
</tbody></table></div>
<h3>Analítica (solo si aceptas)</h3>
<p>Las instala Google Analytics, a través de Google Tag Manager, para contar visitas y saber qué páginas funcionan mejor. Son de terceros: Google Ireland Limited, que puede transferir datos a Google LLC (Estados Unidos) con las garantías del Marco de Privacidad de Datos UE-EE. UU. No se cargan hasta que pulses «Aceptar».</p>
<div class="tblw"><table><thead><tr><th>Nombre</th><th>Para qué</th><th>Duración</th></tr></thead><tbody>
<tr><td>_ga</td><td>Distinguir visitantes de forma anónima.</td><td>2 años</td></tr>
<tr><td>_ga_&lt;ID&gt;</td><td>Guardar el estado de la visita.</td><td>2 años</td></tr>
</tbody></table></div>
<p>No usamos cookies de publicidad ni de redes sociales. Más información sobre Google: <a href="https://policies.google.com/technologies/cookies?hl=es" target="_blank" rel="noopener">policies.google.com/technologies/cookies</a>.</p>
<h3>Cómo aceptar, rechazar o cambiar de opinión</h3>
<p>En tu primera visita verás un aviso con dos botones del mismo tamaño: «Aceptar» y «Rechazar». Si rechazas, la web funciona exactamente igual. Puedes cambiar tu elección en cualquier momento en <a href="#cookies" data-cookies>Configurar cookies</a> (también al final de cada página). Si retiras el permiso, borramos las cookies de Google Analytics de tu navegador. También puedes borrar o bloquear las cookies desde la configuración de tu navegador (Chrome, Safari, Firefox o Edge, en el apartado de privacidad).</p>
<p>Te volvemos a preguntar pasados 24 meses o si cambiamos las cookies que usamos. Última actualización: {POLICY_VERSION}.</p>
<p><a class="pill" href="#cookies" data-cookies>Configurar cookies</a></p>
</article></div></main>
{footer()}'''
    t, d = 'Aviso legal, privacidad y cookies | Catta Nails 29', 'Aviso legal, aviso de privacidad (RGPD) y política de cookies de Catta Nails 29, salón de uñas y formación en Alcantarilla.'
    out['legal'] = page('legal', t, d, legal, ld=None)

    # ---------------- GRACIAS ----------------
    thanks = f'''{header('form')}
<main id="main"><div class="wrap center"><div><svg class="tick" viewBox="0 0 56 56" aria-hidden="true"><circle cx="28" cy="28" r="26.5"/><path d="M16 29l8 8 16-17"/></svg><span class="eyebrow">Solicitud recibida</span><h1 style="margin-top:12px">Gracias. <em>Pilar te contactará.</em></h1>
<p>Pilar revisará tu solicitud y te escribirá por teléfono o Instagram. Mientras tanto, puedes ver sus trabajos.</p>
{('<div class="wastep" id="thWa" hidden><p><b>Último paso, <span id="thName"></span>:</b> envía tus datos a Pilar por WhatsApp para que te cuente fechas y precio. El mensaje ya va escrito.</p><a class="pill wa solid big" id="thWaBtn" href="'+wa('Hola Pilar, acabo de pedir plaza en el curso de uñas.')+'" target="_blank" rel="noopener" data-evt="wa_aviso_curso">'+WAI+'Enviar mis datos a Pilar</a></div>') if WAN else ''}
<div class="ctas" style="justify-content:center"><a class="pill solid" href="{L('home')}">Volver al inicio</a><a class="pill" href="{IG}" target="_blank" rel="noopener">Ver Instagram</a></div></div></div></main>
{footer()}'''
    out['thanks'] = page('thanks', 'Solicitud recibida | Catta Nails 29', 'Gracias por tu solicitud. Pilar la revisará y te contactará.', thanks, noindex=True)
    # 404
    nf = f'''{header('home')}
<main id="main"><div class="wrap center"><div><span class="eyebrow">Error 404</span><h1 style="margin-top:12px">Esta página <em>no existe.</em></h1>
<p>Puede que el enlace haya cambiado. Elige a dónde quieres ir.</p>
<div class="ctas" style="justify-content:center"><a class="pill solid" href="{L('home')}">Ir al inicio</a><a class="pill" href="{L('form')}">Ver el curso</a><a class="pill" href="{L('svc')}">Uñas en Alcantarilla</a></div></div></div></main>
{footer()}'''
    out['404'] = page('thanks', 'Página no encontrada | Catta Nails 29', 'La página que buscas no existe. Vuelve al inicio, al curso o a los servicios del salón.', nf, noindex=True, canon=DOM + '/404')
    # PANEL DE ADMINISTRACIÓN
    acss = open(os.path.join(SRC, 'admin.css'), encoding='utf-8').read()
    ajs = open(os.path.join(SRC, 'admin.js'), encoding='utf-8').read()
    ademo = open(os.path.join(SRC, 'demo.js'), encoding='utf-8').read()
    fonts = font_preload(FONTP) + '<style>' + fontface(FONTP) + '</style>'
    out['admin'] = ('<!doctype html>\n<html lang="es-ES"><head>\n<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n' +
        f'<title>Panel · Catta Nails 29</title><meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#560d2b">'
        f'<meta name="sb-url" content="{SB_URL}"><meta name="sb-key" content="{SB_KEY}"><meta name="site-url" content="{DOM}"><meta name="home-url" content="{L("home")}">' + fonts +
        (f'<style>{acss}</style>' if art else '<link rel="stylesheet" href="/admin.css"><link rel="icon" href="/favicon.svg" type="image/svg+xml">') +
        '\n</head><body>\n' +
        '<div id="app"><p style="padding:24px">Cargando el panel…</p></div><div class="modal" id="modal" hidden role="dialog" aria-modal="true"></div><div class="toast" id="toast" role="status" aria-live="polite"></div>' +
        (f'<script>{ademo}</script><script>{ajs}</script>' if art else '<script src="/admin.js" defer></script>') + '\n</body></html>')
    return out

def write(base, files):
    for name, content in files.items():
        p = os.path.join(base, name); os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(content)

if __name__ == '__main__':
    dist = os.path.join(ROOT, 'out', 'dist'); art = os.path.join(ROOT, 'out', 'art')
    for d in (dist, art):
        shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        shutil.copytree(os.path.join(ROOT, 'site', 'img'), os.path.join(d, 'img'))
        shutil.copytree(os.path.join(ROOT, 'site', 'vid'), os.path.join(d, 'vid'))
        shutil.copytree(os.path.join(ROOT, 'site', 'fonts'), os.path.join(d, 'fonts'))
    names = {'admin': 'admin.html', 'home': 'index.html', 'form': 'formacion.html', 'svc': 'unas-alcantarilla.html', 'legal': 'aviso-legal-privacidad.html', 'thanks': 'gracias.html', 'book': 'reservar.html', 'bookok': 'reserva-enviada.html', 'card': 'tarjeta.html', 'manage': 'mi-cita.html', '404': '404.html'}
    for mode, base in (('dist', dist), ('art', art)):
        pages = make(mode)
        write(base, {names[k]: v for k, v in pages.items()})
    # extras sólo para el paquete desplegable
    shutil.copy(os.path.join(ROOT, 'site', 'favicon.svg'), dist)
    open(os.path.join(dist, 'styles.css'), 'w').write('/* Catta Nails 29 */\n[hidden]{display:none!important}\n' + fontface('/fonts/') + CSS)
    open(os.path.join(dist, 'app.js'), 'w').write(JS)
    shutil.copy(os.path.join(SRC, 'admin.js'), dist); shutil.copy(os.path.join(SRC, 'admin.css'), dist)
    print('ok', os.listdir(dist))
