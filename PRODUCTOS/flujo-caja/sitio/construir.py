#!/usr/bin/env python3
"""Construye el sitio público de nodo-ia (GitHub Pages) desde el repo del agente. Hilo 05.
Uso: NOMBRE="..." DOMICILIO="..." python construir.py <dir_fuente_repo> <dir_salida>
Toma PRODUCTOS/flujo-caja/sitio/cuerpo.html y NEGOCIO/legal/aviso-privacidad.md. Falla si queda algún {{...}}.
"""
import os, re, sys, datetime as dt
from pathlib import Path
import markdown

src, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
URL = "https://nodoiaexp.github.io"
VAL = {
    "NOMBRE_COMPLETO": os.environ.get("NOMBRE", ""),
    "DOMICILIO": os.environ.get("DOMICILIO", ""),
    "CORREO_PRIVACIDAD": "nodoiaexp@gmail.com",
    "PROVEEDOR_CORREO": "Google (Gmail y Google Drive)",
    "URL_AVISO": f"{URL}/aviso-privacidad.html",
}
faltan = [k for k in ("NOMBRE_COMPLETO", "DOMICILIO") if not VAL[k].strip()]
if faltan:
    sys.exit(f"faltan variables: {faltan}")

CAB = ('<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n'
       '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n')

# Página principal: cuerpo tal cual, dentro de un documento completo
cuerpo = (src / "PRODUCTOS/flujo-caja/sitio/cuerpo.html").read_text()
(out / "index.html").write_text(CAB + cuerpo + "\n</html>\n")

# Aviso de privacidad: quita notas internas del borrador y llena datos
md = (src / "NEGOCIO/legal/aviso-privacidad.md").read_text()
lineas = []
salto_cita = False
for l in md.splitlines():
    if l.startswith("> **BORRADOR"):
        salto_cita = True; continue
    if salto_cita and l.startswith(">"):
        continue
    salto_cita = False
    lineas.append(l)
md = "\n".join(lineas)
md = re.sub(r"\s*\*Jorge:[^*]*\*", "", md)                                   # notas para Jorge
md = md.replace("(borrador)", "").replace("que defina Jorge", "")
md = re.sub(r"\*\*Fecha de última actualización:\*\*[^\n]*",
            f"**Fecha de última actualización:** {dt.date.today():%Y-%m-%d}", md)
md = md.replace("puede acudir a la autoridad competente en materia de protección de datos\npersonales.",
                "puede acudir a la autoridad competente en materia de protección de datos\npersonales "
                "(Secretaría Anticorrupción y Buen Gobierno, Ley Federal de Protección de Datos Personales "
                "en Posesión de los Particulares, DOF 20-03-2025).")
for k, v in VAL.items():
    md = md.replace("{{" + k + "}}", v)
resto = re.findall(r"\{\{[A-Z_]+\}\}", md)
if resto:
    sys.exit(f"quedan marcadores: {sorted(set(resto))}")
html = markdown.markdown(md, extensions=["extra"])
estilo = ("<style>:root{--bg:#f7f8f5;--fg:#16202a;--a:#1f4e79}"
          "@media (prefers-color-scheme: dark){:root{--bg:#11161b;--fg:#e8edf1;--a:#8db8e2;color-scheme:dark}}"
          "body{background:var(--bg);color:var(--fg);font:16px/1.6 Arial,sans-serif;max-width:760px;margin:0 auto;"
          "padding:24px max(16px,env(safe-area-inset-left,0px))}a{color:var(--a)}h1{font-size:26px}h2{font-size:19px;margin-top:28px}</style>")
(out / "aviso-privacidad.html").write_text(
    CAB + "<title>Aviso de privacidad · nodo-ia</title>\n" + estilo + "\n</head>\n<body>\n"
    + '<p><a href="./">← nodo-ia</a></p>\n' + html + "\n</body>\n</html>\n")
(out / ".nojekyll").write_text("")
print("ok:", ", ".join(sorted(p.name for p in out.iterdir())))
