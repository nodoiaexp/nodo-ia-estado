#!/usr/bin/env python3
"""QA automático del tablero de flujo de caja (S3). Solo biblioteca estándar.

Uso:
  python3 qa_tablero.py TABLERO.xlsx [--demo] [--escenario ESCENARIO.xlsx]

  --demo        el libro es el demo ficticio (permite "ficticio" en el nombre).
  --escenario   segundo libro con el escenario; se compara su estructura con la base.

Salida: una línea por verificación (1..15) con PASA / FALLA / AVISO.
Código de salida: 1 si hay alguna FALLA, 0 si no.

Limitación: no recalcula fórmulas (no hay LibreOffice en el equipo). Revisa
estructura, insumos y textos. Los valores calculados (saldos, semáforo) quedan
pendientes de una recalculación; ver qa-entrega.md, verificación 11.
Layout esperado: generar_tablero.py (Supuestos C5:C17, Entradas/Flujo filas 4-12, meses C..N).
"""
import argparse
import datetime as dt
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
COLS = list("CDEFGHIJKLMN")
HOJAS_REQ = ["Instrucciones", "Tablero", "Supuestos", "Entradas", "Salidas", "Flujo"]
RE_PROHIBIDO = re.compile(r"revisado por una persona|nuestro equipo", re.I)
RE_REVISADO = re.compile(r"revisado por", re.I)
RE_CLABE = re.compile(r"(?<!\d)\d{18}(?!\d)")
RE_TARJETA = re.compile(r"(?<!\d)\d{15,16}(?!\d)")
RE_SENSIBLE = re.compile(r"contrase|password|e\.?firma|\bCSD\b|\bFIEL\b", re.I)

resultados = []


def reg(num, nombre, estado, detalle=""):
    resultados.append((num, nombre, estado, detalle))


def cargar(ruta):
    z = zipfile.ZipFile(ruta)
    nombres = z.namelist()
    ss = []
    if "xl/sharedStrings.xml" in nombres:
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(M + "si"):
            ss.append("".join(t.text or "" for t in si.iter(M + "t")))
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    rid2t = {r.get("Id"): r.get("Target") for r in rels}
    hojas = {}
    for s in wb.iter(M + "sheet"):
        t = rid2t[s.get(RID)].lstrip("/")
        hojas[s.get("name")] = t if t.startswith("xl/") else "xl/" + t
    celdas, textos = {}, []
    for nombre, ruta_xml in hojas.items():
        d = {}
        for c in ET.fromstring(z.read(ruta_xml)).iter(M + "c"):
            t, v, f = c.get("t"), c.find(M + "v"), c.find(M + "f")
            txt = v.text if v is not None and v.text else None
            val = None
            if t == "s" and txt is not None:
                val = ss[int(txt)]
            elif t == "inlineStr":
                val = "".join(x.text or "" for x in c.iter(M + "t"))
            elif txt is not None:
                if t in ("str", "e"):
                    val = txt
                elif t == "b":
                    val = txt == "1"
                else:
                    try:
                        val = float(txt)
                    except ValueError:
                        val = txt
            if isinstance(val, str):
                textos.append(val)
            d[c.get("r")] = (val, f.text if f is not None else None)
        celdas[nombre] = d
    return {"nombres": nombres, "celdas": celdas, "textos": textos, "hojas": hojas}


def val(lib, hoja, ref):
    return lib["celdas"].get(hoja, {}).get(ref, (None, None))[0]


def fx(lib, hoja, ref):
    return lib["celdas"].get(hoja, {}).get(ref, (None, None))[1]


def es_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def verificar(lib, demo, esc_lib):
    cel = lib["celdas"]
    # 1. Estructura y sin macros ni vínculos externos
    faltan = [h for h in HOJAS_REQ if h not in cel]
    macros = any("vbaProject" in n for n in lib["nombres"])
    externos = any(n.startswith("xl/externalLinks/") for n in lib["nombres"])
    if faltan or macros or externos:
        reg(1, "Estructura, sin macros ni vínculos", "FALLA",
            f"faltan hojas {faltan}; macros={macros}; vínculos externos={externos}")
    else:
        reg(1, "Estructura, sin macros ni vínculos", "PASA", "6 hojas; sin macros ni vínculos externos")

    # 2. Nombre del negocio
    nombre = val(lib, "Supuestos", "C5")
    if not isinstance(nombre, str) or not nombre.strip():
        reg(2, "Nombre del cliente", "FALLA", "Supuestos!C5 vacío")
    elif nombre.strip() == "Mi negocio":
        reg(2, "Nombre del cliente", "FALLA", "sigue 'Mi negocio' (texto de plantilla)")
    elif "ficticio" in nombre.lower() and not demo:
        reg(2, "Nombre del cliente", "FALLA", f"'{nombre}' lleva 'ficticio' fuera de --demo")
    else:
        reg(2, "Nombre del cliente", "PASA", f"'{nombre}'")

    # 3. Mes de inicio: número de serie con día 1
    m = val(lib, "Supuestos", "C6")
    if not es_num(m):
        reg(3, "Mes de inicio (día 1)", "FALLA", "Supuestos!C6 no es fecha")
    else:
        d = dt.date(1899, 12, 30) + dt.timedelta(days=int(m))
        if d.day != 1:
            reg(3, "Mes de inicio (día 1)", "FALLA", f"es {d}, debe ser día 1")
        else:
            reg(3, "Mes de inicio (día 1)", "PASA", f"{d:%Y-%m}")

    # 4-6. Saldo inicial, colchón, crecimiento
    s0, col, crec = (val(lib, "Supuestos", r) for r in ("C7", "C8", "C9"))
    if not es_num(s0) or s0 < 0:
        reg(4, "Saldo inicial", "FALLA", f"valor {s0!r}: debe ser número ≥ 0")
    elif s0 == 0 and not demo:
        reg(4, "Saldo inicial", "AVISO", "0: confirmar con el cliente que no tiene saldo")
    else:
        reg(4, "Saldo inicial", "PASA", f"MX${s0:,.0f}")
    if not es_num(col) or col < 0:
        reg(5, "Colchón mínimo", "FALLA", f"valor {col!r}")
    else:
        reg(5, "Colchón mínimo", "PASA", f"MX${col:,.0f}")
    if not es_num(crec) or not -0.5 <= crec <= 0.5:
        reg(6, "Crecimiento mensual", "FALLA", f"valor {crec!r} fuera de -50 % a 50 %")
    else:
        reg(6, "Crecimiento mensual", "PASA", f"{crec:.1%}")

    # 7. Cobranza suma 100 %
    pcts = [val(lib, "Supuestos", r) for r in ("C11", "C12", "C13")]
    if not all(es_num(p) and 0 <= p <= 1 for p in pcts):
        reg(7, "Cobranza suma 100 %", "FALLA", f"valores {pcts}")
    elif round(sum(pcts), 4) != 1:
        reg(7, "Cobranza suma 100 %", "FALLA", f"suma {sum(pcts):.2%}")
    else:
        reg(7, "Cobranza suma 100 %", "PASA", " / ".join(f"{p:.0%}" for p in pcts) + " = 100 %")

    # 8. Compras y comisiones en rango
    cp, cm = val(lib, "Supuestos", "C16"), val(lib, "Supuestos", "C17")
    if not (es_num(cp) and es_num(cm) and 0 <= cp and 0 <= cm and cp + cm < 1):
        reg(8, "Compras y comisiones", "FALLA", f"compras={cp!r}, comisiones={cm!r}; deben ser ≥0 y sumar <100 %")
    else:
        reg(8, "Compras y comisiones", "PASA", f"compras {cp:.0%}, comisiones {cm:.0%}")

    # 9. Ventas: 12 meses, números o fórmula, sin negativos
    malas = []
    for c in COLS:
        v, f = cel["Entradas"].get(f"{c}5", (None, None))
        if f is None and not (es_num(v) and v >= 0):
            malas.append(c)
    if malas:
        reg(9, "Ventas 12 meses", "FALLA", f"columnas sin venta válida: {malas}")
    else:
        vs = [val(lib, "Entradas", f"{c}5") for c in COLS]
        n_val = sum(1 for v in vs if es_num(v))
        if n_val == 12 and all(v == 0 for v in vs):
            reg(9, "Ventas 12 meses", "AVISO", "todas las ventas son 0")
        else:
            reg(9, "Ventas 12 meses", "PASA", f"{n_val} meses escritos a mano, {12 - n_val} por fórmula")

    # 10. Encadenado de saldos (saldo inicial de cada mes = final del anterior)
    rotas = []
    # En el XML la fórmula va sin "=" inicial.
    if fx(lib, "Flujo", "C5") is None or "Supuestos!$C$7" not in fx(lib, "Flujo", "C5"):
        rotas.append("C5")
    for i, c in enumerate(COLS[1:], start=1):
        if fx(lib, "Flujo", f"{c}5") != f"{COLS[i-1]}9":
            rotas.append(f"{c}5")
    if rotas:
        reg(10, "Saldos encadenados", "FALLA", f"celdas rotas: {rotas}")
    else:
        reg(10, "Saldos encadenados", "PASA", "saldo inicial mes n = saldo final mes n-1")

    # 11. Fórmulas intactas y sin errores (valores pegados o #REF!)
    sin_formula, errores, sin_cache = [], [], 0
    for fila in (6, 7, 9, 11, 12):
        for c in COLS:
            if fx(lib, "Flujo", f"{c}{fila}") is None:
                sin_formula.append(f"{c}{fila}")
            v = val(lib, "Flujo", f"{c}{fila}")
            if isinstance(v, str) and v.startswith("#"):
                errores.append(f"{c}{fila}")
    for h in ("Tablero", "Flujo", "Entradas", "Salidas"):
        for ref, (v, f) in cel.get(h, {}).items():
            if f is not None and v is None:
                sin_cache += 1
            if isinstance(v, str) and v.startswith("#") and f is not None:
                errores.append(f"{h}!{ref}")
    if sin_formula or errores:
        reg(11, "Fórmulas intactas, sin errores", "FALLA",
            f"sin fórmula en Flujo: {sin_formula[:8]}; errores: {errores[:8]}")
    elif sin_cache:
        reg(11, "Fórmulas intactas, sin errores", "AVISO",
            f"{sin_cache} fórmulas sin valor calculado: saldos y semáforo NO verificados numéricamente (falta recalcular)")
    else:
        reg(11, "Fórmulas intactas, sin errores", "PASA", "filas calculadas con fórmula; sin errores")

    # 12. Semáforo OK / BAJO / NEGATIVO
    sem = [fx(lib, "Flujo", f"{c}11") or "" for c in COLS]
    if not all("NEGATIVO" in s and "BAJO" in s and '"OK"' in s for s in sem):
        reg(12, "Semáforo", "FALLA", "la fórmula de la fila 11 no tiene los 3 estados")
    else:
        reg(12, "Semáforo", "PASA", "fórmula con OK/BAJO/NEGATIVO en 12 meses")

    # 13. Escenarios
    if esc_lib is None:
        reg(13, "Escenarios", "PASA", "no se entregó escenario (verificación no aplica)")
    else:
        base_f = {k: v[1] for k, v in cel["Flujo"].items() if v[1]}
        esc_f = {k: v[1] for k, v in esc_lib["celdas"].get("Flujo", {}).items() if v[1]}
        nom_esc = val(esc_lib, "Supuestos", "C5")
        if base_f != esc_f:
            reg(13, "Escenarios", "FALLA", "la hoja Flujo del escenario no tiene las mismas fórmulas")
        elif nom_esc == val(lib, "Supuestos", "C5"):
            reg(13, "Escenarios", "FALLA", "el escenario tiene el mismo nombre del negocio; ponga el nombre del escenario")
        else:
            reg(13, "Escenarios", "PASA", f"estructura igual; nombre '{nom_esc}'")

    # 14. Avisos de IA y lenguaje prohibido
    faltan_av = []
    for h in ("Instrucciones", "Tablero", "Supuestos"):
        textos_h = [v[0] for v in cel.get(h, {}).values() if isinstance(v[0], str)]
        if not any("inteligencia artificial" in t.lower() for t in textos_h):
            faltan_av.append(h)
    prohibidos = [t[:60] for t in lib["textos"] if RE_PROHIBIDO.search(t)]
    revisado = [t[:60] for t in lib["textos"] if RE_REVISADO.search(t)]
    if faltan_av or prohibidos:
        reg(14, "Avisos de IA y lenguaje", "FALLA",
            f"sin aviso de IA en {faltan_av}; frases prohibidas: {prohibidos[:3]}")
    elif revisado:
        reg(14, "Avisos de IA y lenguaje", "AVISO",
            f"aviso dice 'revisado por…': confirmar que Jorge lo revisó o cambiar AVISO_IA ({revisado[0]!r})")
    else:
        reg(14, "Avisos de IA y lenguaje", "PASA", "aviso de IA en 3 hojas; sin frases prohibidas")

    # 15. Datos sensibles
    clabe = [t[:30] for t in lib["textos"] if RE_CLABE.search(t) or RE_TARJETA.search(t)]
    clave = [t[:50] for t in lib["textos"] if RE_SENSIBLE.search(t)]
    if clabe:
        reg(15, "Datos sensibles", "FALLA", f"posible CLABE/tarjeta en texto: {clabe[:2]}")
    elif clave:
        reg(15, "Datos sensibles", "AVISO", f"menciona secretos (¿es 'nunca pedimos'?): {clave[:2]}")
    else:
        reg(15, "Datos sensibles", "PASA", "sin CLABE, tarjetas ni claves en textos")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tablero")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--escenario")
    a = ap.parse_args()
    lib = cargar(a.tablero)
    esc = cargar(a.escenario) if a.escenario else None
    verificar(lib, a.demo, esc)
    fallas = 0
    for num, nombre, estado, detalle in sorted(resultados):
        print(f"{num:02d} {estado:<6} {nombre}: {detalle}")
        fallas += estado == "FALLA"
    print(f"Resumen: {sum(r[2]=='PASA' for r in resultados)} pasan, {fallas} fallan, "
          f"{sum(r[2]=='AVISO' for r in resultados)} avisos de {len(resultados)}")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
