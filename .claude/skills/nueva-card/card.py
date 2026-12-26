#!/usr/bin/env python3
"""Genera una card de azulejos (clara y oscura) para el README de alvaroauth.

Necesita la fuente C059 (fonts-urw-base35) y python3-gi con Pango, Cairo y Rsvg.
Se corre parado en el clon del repo alvaroauth. Ver SKILL.md.
"""
import argparse, glob, os, re, sys
import cairo, gi
for lib, v in (("Pango", "1.0"), ("PangoCairo", "1.0"), ("Rsvg", "2.0")): gi.require_version(lib, v)
from gi.repository import Pango, PangoCairo, Rsvg

DIR = "assets/azulejos"
# de mas oscuro a mas claro
PALETAS = {
    "marron":  ("#4b3a21", "#966f3b", "#bda06e", "#f3eee3"),  # Proyectos
    "verde":   ("#1d4330", "#408160", "#7bab91", "#e8f1ec"),  # 1er anio, 2do sem
    "azul":    ("#233c56", "#4975a1", "#80a2c6", "#e9eff6"),  # 2do anio, 1er sem
    "rojo":    ("#542f2c", "#9d5d58", "#c48f8a", "#f7ecea"),  # 2do anio, 2do sem
    "celeste": ("#0a4346", "#208085", "#6cabae", "#e6f1f2"),  # 3er anio, 1er sem
    "violeta": ("#3f3453", "#79669c", "#a496c1", "#efedf6"),  # 3er anio, 2do sem
    "gris":    ("#3a3d41", "#6a6f76", "#a4a19b", "#f0eeea"),  # Programacion competitiva
}
# fondo, borde, titulo, texto
MODOS = {"claro": ("#ffffff", "#d1d9e0", "#1f2328", "#4a525b"),
         "oscuro": ("#0d1117", "#3d444d", "#f0f6fc", "#aab1bb")}
# px del titulo, x e y del titulo, y del texto, lado del azulejo, alto del marco con 1 linea
NORMAL = (30, "19.1", "42.7", 71.2, 30*.722, 88)
PROYECTO = (26, "19.2", "39.8", 68.3, 26*.722, 85)
RENGLON = 21.2


def contorno(txt, peso, px):
    """Texto a path relativo en 1/40 de px. Devuelve (path, ancho en px)."""
    c = cairo.Context(cairo.SVGSurface(None, 10, 10))
    o = cairo.FontOptions(); o.set_hint_style(cairo.HINT_STYLE_NONE); o.set_hint_metrics(cairo.HINT_METRICS_OFF)
    l = PangoCairo.create_layout(c)
    PangoCairo.context_set_font_options(l.get_context(), o)
    l.get_context().set_round_glyph_positions(False); l.context_changed()
    d = Pango.FontDescription(f"C059 {peso}"); d.set_absolute_size(px * 40 * Pango.SCALE)
    if l.get_context().load_font(d).describe().get_family() != "C059": sys.exit("Falta la fuente C059")
    l.set_font_description(d); l.set_text(txt, -1)
    c.move_to(0, 0); PangoCairo.layout_line_path(c, l.get_line_readonly(0))
    junta = lambda v: " ".join(map(str, v)).replace(" -", "-")
    out, x, y, sx, sy, ancho = [], 0, 0, 0, 0, 0
    for t, p in c.copy_path():
        q = [round(v) for v in p]
        if t == cairo.PATH_CLOSE_PATH: out.append("z"); x, y = sx, sy; continue
        out.append("mlc"[t] + junta(v - (x, y)[i % 2] for i, v in enumerate(q)))
        x, y = q[-2:]
        if t == cairo.PATH_MOVE_TO: sx, sy = x, y
        else: ancho = max(ancho, *q[::2])
    while out and out[-1][0] == "m": out.pop()
    return "".join(out), ancho / 40


def motivo(ref, paleta, letra):
    """ref = card:letra, por ejemplo pc:a. Lo saca de esa card y le cambia los colores."""
    card, cual = ref.split(":")
    defs = re.search(r"<defs>(.*)</defs>", open(f"{DIR}/claro/{card}.svg").read())[1]
    b = defs.index('<g id="b">')
    g = defs[:b] if cual == "a" else defs[b:]
    orig = next(p for p in PALETAS.values() if p[0] in defs)
    for viejo, nuevo in zip(orig, PALETAS[paleta]): g = g.replace(viejo, nuevo)
    return g.replace(f'<g id="{cual}">', f'<g id="{letra}">', 1)


def dibujar(archivos, png, fondo, cols=2, escala=1.6, cw=420, ch=122):
    filas = -(-len(archivos) // cols)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(cw*cols*escala), int(ch*filas*escala))
    c = cairo.Context(s); c.scale(escala, escala)
    c.set_source_rgb(*(int(fondo[i:i+2], 16) / 255 for i in (1, 3, 5))); c.paint()
    for i, f in enumerate(archivos):
        h = Rsvg.Handle.new_from_file(f); _, w, a = h.get_intrinsic_size_in_pixels()
        r = Rsvg.Rectangle(); r.x, r.y, r.width, r.height = 5 + cw*(i % cols), 5 + ch*(i // cols), w, a
        h.render_document(c, r)
    s.write_to_png(png)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ver", metavar="PNG", help="dibuja todas las cards actuales para elegir motivos, y termina")
    p.add_argument("--archivo", help="nombre del svg sin extension, ej: la-joyita")
    p.add_argument("--titulo"); p.add_argument("--texto", nargs="+", help="una o dos lineas")
    p.add_argument("--paleta", choices=PALETAS); p.add_argument("--motivos", nargs=2, metavar="CARD:a|b")
    p.add_argument("--repo", help="nombre del repo en GitHub, para el link")
    p.add_argument("--alt", help="texto alternativo en el README; por defecto 'titulo: texto'")
    p.add_argument("--proyecto", action="store_true", help="medidas de la seccion Proyectos")
    p.add_argument("--alta", action="store_true", help="alto de 2 lineas aunque tenga 1 (si la card de al lado tiene 2)")
    p.add_argument("--despues-de", metavar="CARD", help="agrega la card al README despues de esta")
    p.add_argument("--pisar", action="store_true"); p.add_argument("--muestra", metavar="PREFIJO", help="PREFIJO-claro.png y PREFIJO-oscuro.png")
    a = p.parse_args()
    if not os.path.isdir(DIR): sys.exit("Correlo parado en el clon del repo alvaroauth")
    if a.ver:
        cards = sorted(f for f in glob.glob(f"{DIR}/claro/*.svg") if not f.endswith("/nombre.svg"))
        dibujar(cards, a.ver, "#ffffff", cols=3, escala=1.2)
        return print("En orden, de a 3 por fila:", " ".join(os.path.basename(f)[:-4] for f in cards))
    for k in ("archivo", "titulo", "texto", "paleta", "motivos", "repo"):
        if not getattr(a, k): sys.exit(f"Falta --{k}")
    if len(a.texto) > 2: sys.exit("Como mucho 2 lineas de texto")
    if os.path.exists(f"{DIR}/claro/{a.archivo}.svg") and not a.pisar: sys.exit(f"Ya existe {a.archivo}.svg (usa --pisar)")

    px, tx, ty, sy, lado, alto = PROYECTO if a.proyecto else NORMAL
    if len(a.texto) == 2 or a.alta: alto += 21
    ini = 390 - 4*lado
    titulo, w = contorno(a.titulo, "Bold", px)
    if float(tx) + w > ini - 12: sys.exit(f"El titulo choca con los azulejos: llega a {float(tx)+w:.0f} px, tope {ini-12:.0f}")
    lineas = [contorno(t, "", 16) for t in a.texto]
    for t, (_, w) in zip(a.texto, lineas):
        if 20 + w > 390: sys.exit(f"'{t}' no entra: llega a {20+w:.0f} px, tope 390. Partilo en 2 lineas")
    escapar = lambda t: t.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")
    aria = escapar(f"{a.titulo}: {' '.join(a.texto)}")
    alt = escapar(a.alt) if a.alt else aria
    defs = "<defs>" + motivo(a.motivos[0], a.paleta, "a") + motivo(a.motivos[1], a.paleta, "b") + "</defs>"

    for modo, (fondo, borde, ct, cx) in MODOS.items():
        s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="410" height="{alto+3}" viewBox="0 0 410 {alto+3}" role="img" aria-label="{aria}">'
             f'{defs}<rect x="1.5" y="1.5" width="407" height="{alto}" rx="6" fill="{fondo}" stroke="{borde}"/>'
             f'<rect x="{ini:.2f}" y="21" width="{4*lado:.2f}" height="{lado:.2f}" rx="1.5" fill="{PALETAS[a.paleta][3]}"/>')
        for i in range(4):
            s += f'<use href="#{"ab"[i % 2]}" transform="translate({ini+lado*(i+.5):.2f} {21+lado/2:.2f})scale({(lado-.7)/30:.3f})"/>'
        s += f'<path fill="{ct}" transform="translate({tx} {ty})scale(0.025)" d="{titulo}"/>'
        for i, (d, _) in enumerate(lineas):
            s += f'<path fill="{cx}" transform="translate(20.0 {sy+RENGLON*i:.1f})scale(0.025)" d="{d}"/>'
        open(f"{DIR}/{modo}/{a.archivo}.svg", "w").write(s + "</svg>\n")
        if a.muestra: dibujar([f"{DIR}/{modo}/{c}.svg" for c in ([a.despues_de] if a.despues_de else []) + [a.archivo]], f"{a.muestra}-{modo}.png", fondo)

    o, c = f"./{DIR}/oscuro/{a.archivo}.svg", f"./{DIR}/claro/{a.archivo}.svg"
    linea = (f'<a href="https://github.com/alvaroauth/{a.repo}"><picture>'
             f'<source media="(max-width: 1011px) and (prefers-color-scheme: dark)" srcset="{o}">'
             f'<source media="(min-width: 1012px) and (prefers-color-scheme: dark)" srcset="{o}" width="49.5%">'
             f'<source media="(min-width: 1012px)" srcset="{c}" width="49.5%"><img src="{c}" width="400" alt="{alt}"></picture></a>')
    if not a.despues_de: return print("Linea para el README:\n" + linea)
    r = open("README.md").read().split("\n")
    if any(f"/{a.archivo}.svg" in x for x in r): return print("El README ya tenia esta card, no lo toque")
    pos = [i for i, x in enumerate(r) if f"/claro/{a.despues_de}.svg" in x]
    if len(pos) != 1: sys.exit(f"No encontre la card {a.despues_de} en el README")
    r.insert(pos[0] + 1, linea); open("README.md", "w").write("\n".join(r))
    print(f"Card agregada al README despues de {a.despues_de}")


if __name__ == "__main__":
    main()
