#!/usr/bin/env python3
"""Genera las imágenes del README (assets/) con la hoja de marca del Portal Galivelop.

Hoja: docs/marca.md de este repo, que hereda el núcleo de
https://github.com/Zeldris/Portal-Galivelop/blob/main/docs/marca.md
(papel con retícula de 24 px, filetes, chaflanes, celeste plano con isobatas, sin degradados;
Big Shoulders Display para títulos, Literata para frases y JetBrains Mono para datos).
Movimiento (rasgo de la marca en el perfil): la deriva de las isobatas y la derrota en bucle del banner, la rosa de la
cabecera de Galivelop y las balizas de «Coming soon»; todo en reposo con prefers-reduced-motion.

GitHub muestra los SVG del README como <img>, sin acceso a fuentes externas: cada SVG lleva incrustado un
subconjunto de las tres fuentes (solo los glifos que usa, con el peso fijado).

Uso:
  python3 tools/generar_assets.py <portal> <fuentes>
    <portal>   clon de Zeldris/Portal-Galivelop (logo, isobatas, iconos y separador)
    <fuentes>  carpeta con los woff2 latinos de @fontsource-variable (big-shoulders-display, literata, jetbrains-mono)
Necesita fonttools, brotli y Pillow.
"""
import base64
import io
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image, ImageOps

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / 'assets'

TEMAS = {
    'light': dict(papel='#fbfcfd', reticula='#eef3f6', superficie='#ffffff', filete='#b9cbd6', tinta='#13212b',
                  tinta2='#4a5c69', celeste='#1aa6df', hondo='#0072a8', enlace='#0072a8', alga='#5d7a6a'),
    'dark': dict(papel='#0d171e', reticula='#121e27', superficie='#111f29', filete='#2b3d49', tinta='#e6eef3',
                 tinta2='#9fb2bf', celeste='#1aa6df', hondo='#0b5e88', enlace='#5cc8f2', alga='#8fb09e'),
}

FUENTES = {  # familia: (archivo, peso)
    'T': ('big-shoulders-display-latin-wght-normal.woff2', 800),
    'S': ('literata-latin-wght-normal.woff2', 400),
    'M': ('jetbrains-mono-latin-wght-normal.woff2', 500),
}


def fuente(dir_fuentes: Path, clave: str, texto: str) -> str:
    archivo, peso = FUENTES[clave]
    f = TTFont(dir_fuentes / archivo)
    f = instancer.instantiateVariableFont(f, {'wght': peso})
    op = subset.Options()
    op.flavor = 'woff2'
    op.layout_features = ['kern', 'liga']
    op.name_IDs = []
    s = subset.Subsetter(op)
    s.populate(text=''.join(sorted(set(texto + texto.upper() + ' '))))
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = 'woff2'
    f.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face{{font-family:GV{clave};src:url(data:font/woff2;base64,{b64}) format('woff2')}}"


def estilo(dir_fuentes: Path, textos: dict) -> str:
    caras = '\n'.join(fuente(dir_fuentes, k, v) for k, v in textos.items() if v)
    return (f"<style>\n{caras}\n"
            ".t{font-family:GVT,'Big Shoulders Display','Arial Narrow',sans-serif;font-weight:800}\n"
            ".s{font-family:GVS,Literata,Georgia,serif}\n"
            ".m{font-family:GVM,'JetBrains Mono',ui-monospace,monospace;font-weight:500}\n</style>")


def reticula(t, ancho, alto, x0=0, y0=0):
    lineas = [f'M{x} {y0}V{y0 + alto}' for x in range(x0 + 24, x0 + ancho, 24)]
    lineas += [f'M{x0} {y}H{x0 + ancho}' for y in range(y0 + 24, y0 + alto, 24)]
    return f'<path d="{"".join(lineas)}" stroke="{t["reticula"]}" stroke-width="1"/>'


def chaflan(x, y, w, h, c):
    """Rectángulo con la esquina superior derecha cortada a 45° (la regla 3 de la hoja)."""
    return f'M{x} {y}H{x + w - c}L{x + w} {y + c}V{y + h}H{x}Z'


LOGO = ('<path d="M0 0H100L128 28V128H0Z" fill="#1AA6DF"/><g fill="none" stroke="#fff" stroke-width="12" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M55.4 45.6 A24 24 0 1 0 64 64"/>'
        '<path d="M50 64 H80"/><path d="M71 40 L89.5 88 L108 40"/></g>')


def isobatas(portal: Path) -> str:
    svg = (portal / 'public/marca/isobatas.svg').read_text()
    # A esta escala (0,4) el filete de 1 px se perdería: se engorda para que quede en ~1,2 px.
    return ''.join(re.findall(r'<path[^>]*/>', svg)).replace('stroke-width="1"', 'stroke-width="3"')


# ---------------------------------------------------------------- banner
# Pieza animada del banner (docs/marca.md, «Movimiento»): las isobatas derivan despacio, en dos capas
# que van en sentidos opuestos. Sin animación (o con reducir movimiento) queda la carta estática de siempre.

DERIVA = ('<style>'
          '@keyframes deriva{from{transform:translate(-90px,-26px)}to{transform:translate(90px,26px)}}'
          '.deriva-a,.deriva-b{animation:deriva 11s cubic-bezier(.45,0,.55,1) infinite alternate}'
          '.deriva-b{animation-duration:14s;animation-direction:alternate-reverse}'
          '@media (prefers-reduced-motion:reduce){.deriva-a,.deriva-b{animation:none}}'
          '</style>')


def isobatas_deriva(portal: Path) -> str:
    caminos = re.findall(r'<path[^>]*/>', isobatas(portal))
    finas = ''.join(c for c in caminos if 'stroke-opacity="0.22"' in c)
    marcadas = ''.join(c for c in caminos if 'stroke-opacity="0.22"' not in c)
    return f'<g class="deriva-a">{finas}</g><g class="deriva-b">{marcadas}</g>'


# La derrota: el rumbo trazado en la carta, de A Coruña a galivelop.com. Se dibuja una vez al cargar y se queda.
# El estado final es el de reposo: sin animación (o con reducir movimiento) se ve la línea ya trazada.
CURVA = 'cubic-bezier(0.2,0.7,0.3,1)'
# La derrota se traza, se queda, se desvanece y se vuelve a trazar: un ciclo de 12 s, tranquilo.
DERROTA = ('<style>'
           '@keyframes trazo{0%{stroke-dashoffset:1}32%,100%{stroke-dashoffset:0}}'
           '@keyframes llegada{0%,30%{opacity:0}38%,100%{opacity:1}}'
           '@keyframes ruta{0%,76%{opacity:1}90%,100%{opacity:0}}'
           f'.trazo{{animation:trazo 12s {CURVA} .8s infinite both}}'
           f'.llegada{{animation:llegada 12s {CURVA} .8s infinite both}}'
           '.ruta{animation:ruta 12s linear .8s infinite both}'
           '@media (prefers-reduced-motion:reduce){.trazo,.llegada,.ruta{animation:none}}'
           '</style>')


def derrota(puntos, r=5):
    """Línea discontinua entre los puntos, con un círculo de salida y un rombo de llegada."""
    d = 'M' + 'L'.join(f'{x} {y}' for x, y in puntos)
    (x0, y0), (x1, y1) = puntos[0], puntos[-1]
    hitos = ''.join(f'<path d="M{x - 3} {y}H{x + 3}M{x} {y - 3}V{y + 3}" stroke-width="1.5"/>' for x, y in puntos[1:-1])
    return f'''<defs><mask id="trazo" maskUnits="userSpaceOnUse"><path class="trazo" d="{d}" pathLength="1" stroke-dasharray="1" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></mask></defs>
<g stroke="#fff" fill="none" stroke-linecap="round"><circle cx="{x0}" cy="{y0}" r="{r - 1}" stroke-width="2"/>
<g class="ruta"><g mask="url(#trazo)"><path d="{d}" stroke-width="2" stroke-dasharray="7 6"/>{hitos}</g>
<path class="llegada" d="M{x1} {y1 - r - 3}L{x1 + r + 3} {y1}L{x1} {y1 + r + 3}L{x1 - r - 3} {y1}Z" fill="#fff" stroke="none"/></g></g>'''


B_ANTE = 'AI · BRANDING · CUSTOM DEVELOPMENT'
B_NOMBRE = 'GALIVELOP'
B_LEMA = 'Software, brands and AI for businesses, from Galicia.'
B_DATOS = ['GALIVELOP.COM', 'A CORUÑA · GALICIA', 'BY ÁLVARO GARCÍA GRAÑA']
B_ARIA = 'Galivelop: AI, branding and custom development. Software, brands and AI for businesses, from Galicia'


def banner(t, portal, fuentes):
    W, H, BX = 1000, 260, 680
    css = estilo(fuentes, {'T': B_NOMBRE, 'S': B_LEMA, 'M': B_ANTE + ''.join(B_DATOS)})
    marco = chaflan(0.5, 0.5, W - 1, H - 1, 28)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{B_ARIA}">
{css}
{DERIVA}
{DERROTA}
<defs><clipPath id="marco"><path d="{marco}"/></clipPath></defs>
<g clip-path="url(#marco)">
<rect width="{W}" height="{H}" fill="{t['papel']}"/>
{reticula(t, BX, H)}
<rect x="{BX}" width="{W - BX}" height="{H}" fill="{t['hondo']}"/>
<svg x="{BX}" y="0" width="{W - BX}" height="{H}" viewBox="1400 260 800 650" preserveAspectRatio="xMidYMid slice"><g fill="none" stroke="#fff" stroke-linecap="round">{isobatas_deriva(portal)}</g></svg>
</g>
<path d="{marco}" fill="none" stroke="{t['filete']}" stroke-width="1"/>
<g transform="translate(48 44) scale(0.375)">{LOGO}</g>
<text x="108" y="70" class="m" font-size="13" letter-spacing="1" fill="{t['tinta2']}">{B_ANTE}</text>
<rect x="108" y="84" width="36" height="2" fill="{t['alga']}"/>
<text x="46" y="182" class="t" font-size="92" letter-spacing="2" fill="{t['tinta']}">{B_NOMBRE}</text>
<text x="48" y="226" class="s" font-size="22" fill="{t['tinta2']}">{B_LEMA}</text>
<g class="m" font-size="13" letter-spacing="1" fill="#ffffff">
<text x="{BX + 32}" y="56">{B_DATOS[0]}</text>
<text x="{BX + 32}" y="78" fill-opacity="0.8">{B_DATOS[1]}</text>
<text x="{BX + 32}" y="226" fill-opacity="0.8">{B_DATOS[2]}</text>
</g>
{derrota([(BX + 40, 176), (BX + 116, 140), (BX + 196, 158), (BX + 276, 104)])}
</svg>
'''


# ---------------------------------------------------------------- diagrama

CAJAS = [  # título, frase, dato, color de categoría
    ('INPUT', 'what happens', 'action · event', 'tinta2'),
    ('DETERMINISTIC ENGINE', 'calculates the logic', 'event sourcing · book of deeds', 'hondo'),
    ('LOCAL AI', 'handles the experience', 'runs on consumer hardware', 'alga'),
]
D_PIE = 'PRIVATE · AUDITABLE · NO BLACK BOXES'


def diagrama(t, fuentes):
    W, H = 1000, 264
    xs = [(24, 192), (288, 336), (696, 280)]
    y, h = 48, 144
    css = estilo(fuentes, {'T': ''.join(c[0] for c in CAJAS), 'S': ''.join(c[1] for c in CAJAS),
                           'M': ''.join(c[2] for c in CAJAS) + D_PIE})
    partes = []
    for (x, w), (titulo, frase, dato, cat) in zip(xs, CAJAS):
        cx = x + w / 2
        partes.append(f'<path d="{chaflan(x + .5, y + .5, w, h, 14)}" fill="{t["superficie"]}" stroke="{t["filete"]}"/>')
        partes.append(f'<rect x="{x + .5}" y="{y + .5}" width="{w - 14}" height="4" fill="{t[cat]}"/>')
        partes.append(f'<text x="{cx}" y="{y + 52}" text-anchor="middle" class="t" font-size="28" letter-spacing="0.4" fill="{t["tinta"]}">{titulo}</text>')
        partes.append(f'<text x="{cx}" y="{y + 84}" text-anchor="middle" class="s" font-size="18" fill="{t["tinta2"]}">{frase}</text>')
        partes.append(f'<path d="M{x + 24} {y + 102.5}H{x + w - 24}" stroke="{t["filete"]}" stroke-dasharray="4 4"/>')
        partes.append(f'<text x="{cx}" y="{y + 126}" text-anchor="middle" class="m" font-size="13" letter-spacing="0.6" fill="{t["enlace"] if cat != "tinta2" else t["tinta2"]}">{dato.upper()}</text>')
    for (x1, w1), (x2, _) in zip(xs, xs[1:]):
        a, b, m = x1 + w1 + 12, x2 - 12, y + h / 2
        partes.append(f'<path d="M{a} {m}H{b - 4}" stroke="{t["celeste"]}" stroke-width="2.5"/>')
        partes.append(f'<path d="M{b - 12} {m - 7}L{b} {m}L{b - 12} {m + 7}Z" fill="{t["celeste"]}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Input goes to a deterministic engine that calculates the logic, then to a local AI that handles the experience. Private, auditable, no black boxes.">
{css}
<rect width="{W}" height="{H}" fill="{t['papel']}"/>
{reticula(t, W, H)}
{''.join(partes)}
<rect x="{W / 2 - 18}" y="219" width="36" height="2" fill="{t['alga']}"/>
<text x="{W / 2}" y="245" text-anchor="middle" class="m" font-size="13" letter-spacing="1.2" fill="{t['tinta2']}">{D_PIE}</text>
</svg>
'''


# ---------------------------------------------------------------- versiones para móvil
# En el móvil el README mide ~360 px: las versiones de 1000 px se quedan en un tercio y los datos en mono
# serían ilegibles. Estas miden 600 px de ancho (escala ~0,6) y apilan el contenido.

B_LEMA_MOVIL = ['Software, brands and AI', 'for businesses, from Galicia.']


def banner_movil(t, portal, fuentes):
    W, H, BY = 600, 340, 268
    css = estilo(fuentes, {'T': B_NOMBRE, 'S': ''.join(B_LEMA_MOVIL), 'M': B_ANTE + ''.join(B_DATOS)})
    marco = chaflan(0.5, 0.5, W - 1, H - 1, 28)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{B_ARIA}">
{css}
{DERIVA}
{DERROTA}
<defs><clipPath id="marco"><path d="{marco}"/></clipPath></defs>
<g clip-path="url(#marco)">
<rect width="{W}" height="{H}" fill="{t['papel']}"/>
{reticula(t, W, BY)}
<rect y="{BY}" width="{W}" height="{H - BY}" fill="{t['hondo']}"/>
<svg x="0" y="{BY}" width="{W}" height="{H - BY}" viewBox="1300 400 1000 120" preserveAspectRatio="xMidYMid slice"><g fill="none" stroke="#fff" stroke-linecap="round">{isobatas_deriva(portal)}</g></svg>
</g>
<path d="{marco}" fill="none" stroke="{t['filete']}" stroke-width="1"/>
<g transform="translate(32 32) scale(0.5)">{LOGO}</g>
<text x="112" y="74" class="m" font-size="16" letter-spacing="0.6" fill="{t['tinta2']}">{B_ANTE}</text>
<rect x="112" y="90" width="36" height="2" fill="{t['alga']}"/>
<text x="28" y="178" class="t" font-size="88" letter-spacing="2" fill="{t['tinta']}">{B_NOMBRE}</text>
<text x="32" y="216" class="s" font-size="25" fill="{t['tinta2']}">{B_LEMA_MOVIL[0]}</text>
<text x="32" y="248" class="s" font-size="25" fill="{t['tinta2']}">{B_LEMA_MOVIL[1]}</text>
<g class="m" font-size="17" letter-spacing="0.8" fill="#ffffff">
<text x="32" y="{BY + 44}">{B_DATOS[0]}</text>
<text x="{W - 32}" y="{BY + 44}" text-anchor="end" fill-opacity="0.8">{B_DATOS[1]}</text>
</g>
{derrota([(212, BY + 40), (250, BY + 24), (298, BY + 46), (342, BY + 30)], r=4)}
</svg>
'''


def diagrama_movil(t, fuentes):
    W, x, w, h, hueco, y0 = 600, 32, 536, 132, 44, 32
    css = estilo(fuentes, {'T': ''.join(c[0] for c in CAJAS), 'S': ''.join(c[1] for c in CAJAS),
                           'M': ''.join(c[2] for c in CAJAS) + D_PIE})
    partes, cx = [], x + w / 2
    for i, (titulo, frase, dato, cat) in enumerate(CAJAS):
        y = y0 + i * (h + hueco)
        partes.append(f'<path d="{chaflan(x + .5, y + .5, w, h, 14)}" fill="{t["superficie"]}" stroke="{t["filete"]}"/>')
        partes.append(f'<rect x="{x + .5}" y="{y + .5}" width="{w - 14}" height="4" fill="{t[cat]}"/>')
        partes.append(f'<text x="{cx}" y="{y + 48}" text-anchor="middle" class="t" font-size="34" letter-spacing="0.4" fill="{t["tinta"]}">{titulo}</text>')
        partes.append(f'<text x="{cx}" y="{y + 80}" text-anchor="middle" class="s" font-size="22" fill="{t["tinta2"]}">{frase}</text>')
        partes.append(f'<path d="M{x + 32} {y + 96.5}H{x + w - 32}" stroke="{t["filete"]}" stroke-dasharray="4 4"/>')
        partes.append(f'<text x="{cx}" y="{y + 120}" text-anchor="middle" class="m" font-size="16" letter-spacing="0.6" fill="{t["enlace"] if cat != "tinta2" else t["tinta2"]}">{dato.upper()}</text>')
        if i < len(CAJAS) - 1:
            a, b = y + h + 8, y + h + hueco - 8
            partes.append(f'<path d="M{cx} {a}V{b - 4}" stroke="{t["celeste"]}" stroke-width="2.5"/>')
            partes.append(f'<path d="M{cx - 7} {b - 12}L{cx} {b}L{cx + 7} {b - 12}Z" fill="{t["celeste"]}"/>')
    yp = y0 + 3 * h + 2 * hueco
    H = yp + 92
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Input goes to a deterministic engine that calculates the logic, then to a local AI that handles the experience. Private, auditable, no black boxes.">
{css}
<rect width="{W}" height="{H}" fill="{t['papel']}"/>
{reticula(t, W, H)}
{''.join(partes)}
<rect x="{W / 2 - 18}" y="{yp + 32}" width="36" height="2" fill="{t['alga']}"/>
<text x="{W / 2}" y="{yp + 62}" text-anchor="middle" class="m" font-size="17" letter-spacing="1" fill="{t['tinta2']}">{D_PIE}</text>
</svg>
'''


# ---------------------------------------------------------------- iconos y separador

ICONOS = {  # nombre en assets: icono de src/assets/iconos/ del portal
    'icon-fullstack': 'papel-ventana',   # «Del prototipo al producto»
    'icon-local-ai': 'codigo',           # línea «IA local»
    'icon-deterministic': 'historial',   # event sourcing: el historial manda
    'icon-agents': 'compas',             # línea «Método» (Galivelop-workflow)
}


# ---------------------------------------------------------------- cabeceras de sección

SECCIONES = [  # slug, título, pista
    ('galivelop', 'Galivelop', 'services · products · galivelop.com'),
    ('workshop', 'The workshop', 'projects · downloads · coming soon'),
    ('about-me', 'About me', 'experience · stack · philosophy'),
    ('contact', 'Contact', 'reply within 5 working days'),
]


# ---------------------------------------------------------------- botones de la cabecera

BOTONES = [  # slug, texto, principal
    ('button-galivelop', 'GALIVELOP.COM', True),
    ('button-workshop', 'THE WORKSHOP', False),
]


def boton(t, fuentes, texto, principal):
    """Botón con chaflán: el principal en hondo, el secundario con filete."""
    W, H = 260, 56
    css = estilo(fuentes, {'T': texto + '→'})
    marco = chaflan(0.5, 0.5, W - 1, H - 1, 14)
    fondo, borde, tinta = ((t['hondo'], t['hondo'], '#ffffff') if principal
                           else (t['superficie'], t['filete'], t['tinta']))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{texto.title()}">
{css}
<path d="{marco}" fill="{fondo}" stroke="{borde}" stroke-width="1"/>
<text x="{W / 2}" y="37" text-anchor="middle" class="t" font-size="24" letter-spacing="1.5" fill="{tinta}">{texto} →</text>
</svg>
'''


# ---------------------------------------------------------------- tira del stack

STACK = [  # tecnología, grupo (color de la marca)
    ('TYPESCRIPT', 'hondo'), ('REACT', 'hondo'), ('NODE · FASTIFY', 'hondo'), ('JAVA · SPRING BOOT', 'hondo'),
    ('PYTHON', 'alga'), ('RUST · TAURI', 'alga'), ('POSTGRESQL', 'tinta2'), ('SQLITE', 'tinta2'),
    ('OLLAMA', 'alga'), ('CLAUDE CODE', 'alga'),
]


def stack(t, fuentes, movil):
    cols = 2 if movil else 5
    W, gap, h, pad = (600, 16, 64, 24) if movil else (1000, 16, 56, 24)
    fs, ls = (20, 0.8) if movil else (14, 0.3)
    w = (W - 2 * pad - (cols - 1) * gap) / cols
    filas = (len(STACK) + cols - 1) // cols
    H = 2 * pad + filas * h + (filas - 1) * gap
    css = estilo(fuentes, {'M': ''.join(n for n, _ in STACK)})
    partes = []
    for i, (nombre, cat) in enumerate(STACK):
        x, y = pad + (i % cols) * (w + gap), pad + (i // cols) * (h + gap)
        partes.append(f'<path d="{chaflan(x + .5, y + .5, w, h, 10)}" fill="{t["superficie"]}" stroke="{t["filete"]}"/>')
        partes.append(f'<rect x="{x + .5}" y="{y + .5}" width="4" height="{h}" fill="{t[cat]}"/>')
        partes.append(f'<text x="{x + w / 2 + 2}" y="{y + h / 2 + fs * 0.36}" text-anchor="middle" class="m" font-size="{fs}" letter-spacing="{ls}" fill="{t["tinta"]}">{nombre}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="Day-to-day stack: {', '.join(n.title() for n, _ in STACK)}">
{css}
<rect width="{W}" height="{H:.0f}" fill="{t['papel']}"/>
{reticula(t, W, int(H))}
{''.join(partes)}
</svg>
'''


def rosa(t, cx, cy, R):
    """Rosa de los vientos de ocho puntas, de trazo, con una aguja que busca el norte y luego oscila."""
    def punta(ang, largo, ancho):
        from math import cos, sin, radians
        a = radians(ang)
        px, py = cx + largo * sin(a), cy - largo * cos(a)
        lx, ly = cx + ancho * sin(a - radians(90)), cy - ancho * cos(a - radians(90))
        rx, ry = cx + ancho * sin(a + radians(90)), cy - ancho * cos(a + radians(90))
        return f'M{lx:.1f} {ly:.1f}L{px:.1f} {py:.1f}L{rx:.1f} {ry:.1f}'
    puntas = ''.join(punta(a, R * (1 if a % 90 == 0 else 0.62), R * 0.14) for a in range(0, 360, 45))
    marcas = ''.join(f'<path d="M{cx} {cy - R - 4}V{cy - R + 1}" transform="rotate({a} {cx} {cy})"/>' for a in range(0, 360, 30))
    ag, an = R * 0.82, R * 0.16
    aguja = (f'<path d="M{cx} {cy - ag}L{cx + an} {cy}H{cx - an}Z" fill="{t["celeste"]}" stroke="{t["tinta"]}" stroke-width="1.2" stroke-linejoin="round"/>'
             f'<path d="M{cx} {cy + ag}L{cx + an} {cy}H{cx - an}Z" fill="{t["superficie"]}" stroke="{t["tinta"]}" stroke-width="1.2" stroke-linejoin="round"/>'
             f'<circle cx="{cx}" cy="{cy}" r="2.2" fill="{t["tinta"]}"/>')
    anim = ('<style>'
            '@keyframes busca{0%{transform:rotate(-150deg)}62%{transform:rotate(9deg)}82%{transform:rotate(-3deg)}100%{transform:rotate(0)}}'
            '@keyframes oscila{from{transform:rotate(-4deg)}to{transform:rotate(4deg)}}'
            f'.busca,.oscila{{transform-box:fill-box;transform-origin:center}}'
            f'.busca{{animation:busca 2.6s {CURVA} .4s both}}'
            '.oscila{animation:oscila 6s ease-in-out 3s infinite alternate both}'
            '@media (prefers-reduced-motion:reduce){.busca,.oscila{animation:none}}'
            '</style>')
    return (f'{anim}<g fill="none" stroke="{t["tinta2"]}" stroke-width="1" stroke-linejoin="round" stroke-opacity="0.55">'
            f'<circle cx="{cx}" cy="{cy}" r="{R}"/>{marcas}<path d="{puntas}"/></g>'
            f'<g class="busca"><g class="oscila">{aguja}</g></g>')


def cabecera(t, fuentes, n, titulo, pista, movil):
    """Tira de sección: bloque hondo con el número, título y pista de lo que hay dentro."""
    W, H, B = (600, 96, 84) if movil else (1000, 72, 72)
    num, tit, pis = f'{n:02d}', titulo.upper(), pista.upper()
    css = estilo(fuentes, {'T': num + tit, 'M': pis})
    marco = chaflan(0.5, 0.5, W - 1, H - 1, 14)
    if movil:
        textos = (f'<text x="{B / 2}" y="63" text-anchor="middle" class="t" font-size="42" fill="#fff">{num}</text>'
                  f'<text x="{B + 22}" y="46" class="t" font-size="38" letter-spacing="0.5" fill="{t["tinta"]}">{tit}</text>'
                  f'<text x="{B + 23}" y="74" class="m" font-size="16" letter-spacing="0.6" fill="{t["tinta2"]}">{pis}</text>')
    else:
        textos = (f'<text x="{B / 2}" y="49" text-anchor="middle" class="t" font-size="36" fill="#fff">{num}</text>'
                  f'<text x="{B + 24}" y="49" class="t" font-size="36" letter-spacing="0.5" fill="{t["tinta"]}">{tit}</text>'
                  f'<text x="{W - 32}" y="42" text-anchor="end" class="m" font-size="13" letter-spacing="1" fill="{t["tinta2"]}">{pis}</text>')
    # solo la cabecera de Galivelop lleva la rosa: es la sección principal
    brujula = '' if n != 1 else (rosa(t, 540, 48, 30) if movil else rosa(t, 596, 36, 24))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{titulo}">
{css}
<defs><clipPath id="marco"><path d="{marco}"/></clipPath></defs>
<g clip-path="url(#marco)">
<rect width="{W}" height="{H}" fill="{t['papel']}"/>
{reticula(t, W - B, H, B)}
<rect width="{B}" height="{H}" fill="{t['hondo']}"/>
</g>
<path d="{marco}" fill="none" stroke="{t['filete']}" stroke-width="1"/>
{textos}
{brujula}
</svg>
'''


# ---------------------------------------------------------------- balizas de «Coming soon»
# Cada proyecto es un canal con una baliza por fase. Al cargar, el barco avanza hasta la última fase hecha y se
# queda meciéndose; las balizas que pasa se rellenan y la siguiente late (docs/marca.md, «Movimiento»).

PROXIMOS = [  # nombre, fases hechas, fases
    ('GALIVELOP FORGE', 1, 8),
    ('GALIVELOP WATCH', 1, 7),
    ('GALIVELOP ADE', 2, 6),
]
POR_FASE, INICIO, ESCALON = 0.5, 0.6, 0.15  # segundos


def balizas(t, fuentes, movil):
    if movil:
        W, fila, x0, x1, fs, r = 600, 84, 40, 560, 18, 8
    else:
        W, fila, x0, x1, fs, r = 1000, 52, 320, 880, 14, 6
    H = 24 + fila * len(PROXIMOS) + (20 if movil else 8)  # sitio para el aro de la última baliza
    textos = ''.join(n for n, *_ in PROXIMOS) + '0123456789/ ' + 'PHASES'
    css = estilo(fuentes, {'M': textos})
    claves, partes = [], []
    for i, (nombre, hechas, total) in enumerate(PROXIMOS):
        y = 24 + fila * i + (fila - 4 if movil else fila / 2)
        ty = y - 32 if movil else y + 5
        tx = 32 if movil else 24
        paso = (x1 - x0) / (total - 1)
        xs = [x0 + paso * k for k in range(total)]
        xf = xs[hechas - 1]
        dur = POR_FASE * max(hechas - 1, 1)
        ini = INICIO + ESCALON * i
        partes.append(f'<text x="{tx}" y="{ty}" class="m" font-size="{fs}" letter-spacing="0.8" fill="{t["tinta"]}">{nombre}</text>')
        partes.append(f'<text x="{W - 24}" y="{ty if movil else y + 5}" text-anchor="end" class="m" font-size="{fs}" letter-spacing="0.8" fill="{t["tinta2"]}">{hechas} / {total}</text>')
        partes.append(f'<path d="M{x0} {y}H{x1}" stroke="{t["filete"]}" stroke-width="1.5" stroke-dasharray="4 5"/>')
        if hechas > 1:
            partes.append(f'<path class="canal" style="animation-duration:{dur}s;animation-delay:{ini}s" d="M{x0} {y}H{xf}" pathLength="1" stroke-dasharray="1" stroke="{t["celeste"]}" stroke-width="2.5"/>')
        for k, x in enumerate(xs):
            if k < hechas:
                retraso = ini + (dur * k / (hechas - 1) if hechas > 1 else 0)
                partes.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t["superficie"]}" stroke="{t["hondo"]}" stroke-width="2"/>')
                partes.append(f'<circle class="baliza" style="animation-delay:{retraso:.2f}s" cx="{x}" cy="{y}" r="{r}" fill="{t["hondo"]}"/>')
            else:
                if k == hechas:  # la siguiente fase: un aro que late despacio
                    partes.append(f'<circle class="pulso" style="animation-delay:{ini + dur + 0.4:.2f}s" cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{t["celeste"]}" stroke-width="2"/>')
                partes.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t["superficie"]}" stroke="{t["celeste"] if k == hechas else t["tinta2"]}" stroke-opacity="{0.9 if k == hechas else 0.45}" stroke-width="2"/>')
        # el barco, visto de lado, navega sobre el canal y se para encima de la última baliza hecha
        e = 1.3 if movil else 1
        claves.append(f'@keyframes rumbo{i}{{from{{transform:translateX({(x0 - xf) / e:.1f}px)}}to{{transform:translateX(0)}}}}')
        partes.append(f'<g transform="translate({xf} {y - r - 3}) scale({e})"><g class="barco" style="animation-name:rumbo{i};'
                      f'animation-duration:{dur if hechas > 1 else 0.01}s;animation-delay:{ini}s">'
                      f'<g class="vaiven" style="animation-delay:{ini + dur + 0.2:.2f}s">'
                      f'<path d="M-4 -7H4L6 -3H-6Z" fill="{t["superficie"]}" stroke="{t["tinta"]}" stroke-width="1.2" stroke-linejoin="round"/>'
                      f'<path d="M-13 -3H14L9 3H-9Z" fill="{t["celeste"]}" stroke="{t["tinta"]}" stroke-width="1.2" stroke-linejoin="round"/></g></g></g>')
    anim = ('<style>' + ''.join(claves) +
            '@keyframes canal{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}'
            '@keyframes baliza{from{opacity:0}to{opacity:1}}'
            '.canal{animation:canal linear both}'
            '.barco{animation-timing-function:linear;animation-fill-mode:both}'
            '.baliza{animation:baliza .3s ease-out both}'
            '@keyframes vaiven{from{transform:translateY(0) rotate(0)}to{transform:translateY(-1.5px) rotate(-3deg)}}'
            '.vaiven{transform-box:fill-box;transform-origin:50% 100%;animation:vaiven 1.8s ease-in-out infinite alternate}'
            '@keyframes pulso{0%{transform:scale(1);opacity:.7}70%,100%{transform:scale(2.1);opacity:0}}'
            '.pulso{transform-box:fill-box;transform-origin:center;animation:pulso 2.8s ease-out infinite backwards}'
            '@media (prefers-reduced-motion:reduce){.canal,.barco,.baliza,.vaiven,.pulso{animation:none}.pulso{opacity:0}}'
            '</style>')
    nombres = ', '.join(f'{n.title()} {h} of {f} phases' for n, h, f in PROXIMOS)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Coming soon: {nombres}">
{css}
{anim}
<rect width="{W}" height="{H}" fill="{t['papel']}"/>
{reticula(t, W, H)}
{''.join(partes)}
</svg>
'''


# Monogramas de las empresas con las que trabaja Galivelop: los mismos trazos que en galivelop.com
# (src/components/ClientMark.tsx de Zeldris/galivelop). Imitan su logo, no son el archivo original.
CLIENTES = {  # slug: (viewBox, trazos); los dos con el mismo alto para que salgan a la misma escala
    'orienteed': ('0 -2 64 68', '<circle cx="30" cy="35" r="19" stroke-width="9"/>'
                  '<path d="M37.2 7.9A28 28 0 0 1 56.3 25.4" stroke-width="5"/>'),
    'voa': ('0 0 120 68', '<path d="M6 6L20 46L34 6" stroke-width="2.5"/>'
            '<path d="M45.9 11.9A20 20 0 1 1 40 26" stroke-width="5"/>'
            '<path d="M86 46L100 6L114 46" stroke-width="2.5"/><path d="M30 60L90 60" stroke-width="1.5"/>'),
}


def clientes(t):
    for slug, (caja, trazos) in CLIENTES.items():
        ancho, alto = caja.split()[2:]
        yield slug, (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{caja}" width="{ancho}" height="{alto}">'
                     f'<g fill="none" stroke="{t["tinta"]}" stroke-linecap="round" stroke-linejoin="round">'
                     f'{trazos}</g></svg>')


def iconos(portal):
    for nombre, origen in ICONOS.items():
        svg = (portal / f'src/assets/iconos/{origen}.svg').read_text()
        for tema, t in TEMAS.items():
            (SALIDA / f'{nombre}-{tema}.svg').write_text(svg.replace('currentColor', t['enlace']))


def separador(portal):
    im = Image.open(portal / 'public/marca/separador.webp').convert('RGBA')
    im.save(SALIDA / 'separator-light.webp', quality=90)
    r, g, b, a = im.split()
    inv = ImageOps.invert(Image.merge('RGB', (r, g, b)))
    Image.merge('RGBA', (*inv.split(), a)).save(SALIDA / 'separator-dark.webp', quality=90)


def main():
    portal, fuentes = Path(sys.argv[1]), Path(sys.argv[2])
    for tema, t in TEMAS.items():
        (SALIDA / f'banner-{tema}.svg').write_text(banner(t, portal, fuentes))
        for slug, svg in clientes(t):
            (SALIDA / f'client-{slug}-{tema}.svg').write_text(svg)
        (SALIDA / f'approach-{tema}.svg').write_text(diagrama(t, fuentes))
        (SALIDA / f'banner-mobile-{tema}.svg').write_text(banner_movil(t, portal, fuentes))
        (SALIDA / f'approach-mobile-{tema}.svg').write_text(diagrama_movil(t, fuentes))
        for slug, texto, principal in BOTONES:
            (SALIDA / f'{slug}-{tema}.svg').write_text(boton(t, fuentes, texto, principal))
        (SALIDA / f'stack-{tema}.svg').write_text(stack(t, fuentes, False))
        (SALIDA / f'stack-mobile-{tema}.svg').write_text(stack(t, fuentes, True))
        (SALIDA / f'coming-soon-{tema}.svg').write_text(balizas(t, fuentes, False))
        (SALIDA / f'coming-soon-mobile-{tema}.svg').write_text(balizas(t, fuentes, True))
        for n, (slug, titulo, pista) in enumerate(SECCIONES, 1):
            (SALIDA / f'section-{slug}-{tema}.svg').write_text(cabecera(t, fuentes, n, titulo, pista, False))
            (SALIDA / f'section-{slug}-mobile-{tema}.svg').write_text(cabecera(t, fuentes, n, titulo, pista, True))
    iconos(portal)
    separador(portal)


if __name__ == '__main__':
    main()
