#!/usr/bin/env python3
"""Genera el tablero de flujo de caja (S3) de nodo-ia: plantilla vacía y demo con datos ficticios.
Uso: python generar_tablero.py <carpeta_salida>
Salidas: tablero-flujo-caja-plantilla.xlsx y tablero-flujo-caja-demo.xlsx
"""
import sys, datetime as dt
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L

F = "Arial"
AZUL = Font(name=F, color="0000FF")
NEGRO = Font(name=F)
VERDE = Font(name=F, color="008000")
NEG = Font(name=F, bold=True)
TIT = Font(name=F, bold=True, size=14)
SUB = Font(name=F, italic=True, size=9, color="555555")
HDR = Font(name=F, bold=True, color="FFFFFF")
F_HDR = PatternFill("solid", fgColor="1F4E79")
F_IN = PatternFill("solid", fgColor="FFF2CC")      # celda para llenar
F_TOT = PatternFill("solid", fgColor="DDEBF7")
LINEA = Border(top=Side(style="thin", color="1F4E79"))
MON = '$#,##0;($#,##0);"-"'
PCT = "0.0%"
MES = "mmm-yy"
C0, CN = 3, 14                                       # columnas C..N = meses 1..12
MESES = [L(c) for c in range(C0, CN + 1)]
AVISO_IA = "Elaborado con asistencia de inteligencia artificial y verificaciones automáticas."
AVISO_FISCAL = "Herramienta de planeación. No es asesoría fiscal ni contable: su contador valida rubros e impuestos."


def encabezado(ws, titulo, nota):
    ws["B1"] = titulo; ws["B1"].font = TIT
    ws["B2"] = nota; ws["B2"].font = SUB
    ws.column_dimensions["A"].width = 2
    ws.column_dimensions["B"].width = 44
    for c in MESES:
        ws.column_dimensions[c].width = 12
    ws.column_dimensions["O"].width = 14


def fila_meses(ws, fila=4):
    ws.cell(fila, 2, "Concepto (MX$, con IVA, como entra o sale del banco)").font = HDR
    ws.cell(fila, 2).fill = F_HDR
    for i, c in enumerate(MESES):
        cel = ws[f"{c}{fila}"]
        cel.value = f"=EDATE(Supuestos!$C$6,{i})"
        cel.number_format = MES; cel.font = HDR; cel.fill = F_HDR
        cel.alignment = Alignment(horizontal="center")
    ws.cell(fila, 15, "Total 12 m").font = HDR
    ws.cell(fila, 15).fill = F_HDR
    ws.freeze_panes = ws.cell(fila + 1, 3)


def fila(ws, r, etiqueta, valores, entrada, total=True, negrita=False):
    """valores: lista de 12 (número, fórmula o None)."""
    ws.cell(r, 2, etiqueta).font = NEG if negrita else NEGRO
    for c, v in zip(MESES, valores):
        cel = ws[f"{c}{r}"]
        cel.value = v
        cel.number_format = MON
        es_formula = isinstance(v, str) and v.startswith("=")
        cel.font = (NEG if negrita else NEGRO) if es_formula else AZUL
        if entrada and not es_formula:
            cel.fill = F_IN
    if total:
        t = ws.cell(r, 15, f"=SUM(C{r}:N{r})")
        t.number_format = MON; t.font = NEG
    if negrita:
        for c in range(2, 16):
            ws.cell(r, c).fill = F_TOT; ws.cell(r, c).border = LINEA


def construir(demo: bool, salida: Path):
    wb = Workbook()

    # ---------------- Instrucciones ----------------
    ins = wb.active; ins.title = "Instrucciones"
    ins.column_dimensions["A"].width = 2; ins.column_dimensions["B"].width = 110
    textos = [
        ("Tablero de flujo de caja a 12 meses", TIT),
        ("EJEMPLO CON DATOS FICTICIOS: Papelería y Regalos La Esquina (negocio inventado)." if demo
         else "Plantilla para llenar. Cambie solo las celdas amarillas.", NEG),
        ("", NEGRO),
        ("Cómo se usa (15 minutos al mes):", NEG),
        ("1. Hoja Supuestos: nombre del negocio, mes de inicio, saldo en bancos y caja hoy, colchón mínimo y cómo le pagan sus clientes.", NEGRO),
        ("2. Hoja Entradas: ventas esperadas por mes (con IVA). El mes 2 en adelante se calcula con el crecimiento; puede escribir encima.", NEGRO),
        ("   La cobranza se reparte sola: contado, a 30 y a 60 días. Agregue cobros pendientes de hoy, préstamos u otros ingresos.", NEGRO),
        ("3. Hoja Salidas: pagos fijos por mes (nómina, renta, servicios, créditos, impuestos, retiros). Compras y comisiones salen del % de ventas.", NEGRO),
        ("4. Hoja Flujo: saldo de cada mes y semáforo (OK / BAJO el colchón / NEGATIVO). No se edita.", NEGRO),
        ("5. Hoja Tablero: resumen y gráficas. Es la hoja para revisar con el dueño o el contador.", NEGRO),
        ("6. Cada mes: reemplace el mes que terminó con lo real (estado de cuenta) y vuelva a mirar el Tablero.", NEGRO),
        ("", NEGRO),
        ("Colores: amarillo con texto azul = dato que usted escribe · negro = fórmula · verde = viene de otra hoja.", NEGRO),
        ("Funciona en Excel 2010+ y Google Sheets (Archivo > Importar). Sin macros.", NEGRO),
        ("", NEGRO),
        (AVISO_FISCAL, SUB),
        (AVISO_IA, SUB),
        ("nodo-ia · contacto: nodoiaexp@gmail.com", SUB),
    ]
    for i, (t, f) in enumerate(textos, start=1):
        ins.cell(i, 2, t).font = f
        ins.cell(i, 2).alignment = Alignment(wrap_text=True, vertical="top")

    # ---------------- Supuestos ----------------
    sup = wb.create_sheet("Supuestos")
    sup.column_dimensions["A"].width = 2; sup.column_dimensions["B"].width = 46
    sup.column_dimensions["C"].width = 18; sup.column_dimensions["D"].width = 60
    sup["B1"] = "Supuestos"; sup["B1"].font = TIT
    sup["B2"] = "Cambie solo las celdas amarillas."; sup["B2"].font = SUB
    filas = [  # (fila, etiqueta, valor_demo, valor_plantilla, formato, nota)
        (5, "Nombre del negocio", "Papelería y Regalos La Esquina (ficticio)", "Mi negocio", None, ""),
        (6, "Primer mes del tablero", dt.date(2027, 1, 1), dt.date(2027, 1, 1), MES, "Use el día 1 del mes."),
        (7, "Saldo en bancos y caja al inicio (MX$)", 120000, 0, MON, "Suma de cuentas y efectivo disponible."),
        (8, "Colchón mínimo deseado (MX$)", 60000, 0, MON, "Regla práctica: 1 mes de pagos fijos."),
        (9, "Crecimiento mensual de ventas", 0.01, 0.0, PCT, "Solo se usa si no escribe ventas a mano del mes 2 en adelante."),
        (11, "Ventas cobradas el mismo mes", 0.70, 1.0, PCT, "Contado, tarjeta, transferencia."),
        (12, "Ventas cobradas al mes siguiente (30 días)", 0.25, 0.0, PCT, "Crédito a 30 días."),
        (13, "Ventas cobradas a los 2 meses (60 días)", 0.05, 0.0, PCT, "Crédito a 60 días."),
        (16, "Compras / costo de mercancía (% de ventas)", 0.52, 0.0, PCT, "Se paga el mismo mes que se vende (supuesto simple)."),
        (17, "Comisiones de venta y de cobro (% de ventas)", 0.03, 0.0, PCT, "Terminal, plataformas, vendedores."),
    ]
    for r, et, vd, vp, fmt, nota in filas:
        sup.cell(r, 2, et).font = NEGRO
        c = sup.cell(r, 3, vd if demo else vp)
        c.font = AZUL; c.fill = F_IN
        if fmt: c.number_format = fmt
        sup.cell(r, 4, nota).font = SUB
    sup["B10"] = "Cómo le pagan sus clientes (debe sumar 100 %)"; sup["B10"].font = NEG
    sup["B14"] = "Suma de cobranza"; sup["C14"] = "=C11+C12+C13"; sup["C14"].number_format = PCT
    sup["D14"] = '=IF(ROUND(C14,4)=1,"OK","REVISAR: debe sumar 100 %")'; sup["D14"].font = NEG
    sup["B15"] = "Costos que dependen de las ventas"; sup["B15"].font = NEG
    dv = DataValidation(type="decimal", operator="between", formula1="0", formula2="1",
                        error="Escriba un porcentaje entre 0 % y 100 %.")
    sup.add_data_validation(dv)
    for r in (11, 12, 13, 16, 17):
        dv.add(f"C{r}")
    sup["B19"] = AVISO_FISCAL; sup["B19"].font = SUB
    sup["B20"] = AVISO_IA; sup["B20"].font = SUB

    # ---------------- Entradas ----------------
    ent = wb.create_sheet("Entradas")
    encabezado(ent, "Entradas de efectivo", "Ventas en amarillo; la cobranza se calcula con los % de Supuestos.")
    fila_meses(ent)
    ventas_demo = [175000, 170000, 190000, 200000, 235000, 205000, 195000, 245000, 210000, 205000, 235000, 295000]
    ventas = ventas_demo if demo else [0] + [f"={MESES[i-1]}5*(1+Supuestos!$C$9)" for i in range(1, 12)]
    fila(ent, 5, "Ventas del mes (facturado, con IVA)", ventas, entrada=True)
    fila(ent, 6, "  Cobrado de contado", [f"={c}5*Supuestos!$C$11" for c in MESES], False)
    fila(ent, 7, "  Cobrado a 30 días (ventas del mes anterior)",
         [0] + [f"={MESES[i-1]}5*Supuestos!$C$12" for i in range(1, 12)], False)
    fila(ent, 8, "  Cobrado a 60 días (ventas de hace 2 meses)",
         [0, 0] + [f"={MESES[i-2]}5*Supuestos!$C$13" for i in range(2, 12)], False)
    ent["C7"].font = NEGRO; ent["C8"].font = NEGRO; ent["D8"].font = NEGRO   # ceros fijos: no hay meses previos
    cxc = [40000, 8000] + [0] * 10 if demo else [0] * 12
    fila(ent, 9, "Cobro de cuentas por cobrar que ya existían", cxc, True)
    fila(ent, 10, "Préstamos o aportaciones recibidas", [0] * 12, True)
    fila(ent, 11, "Otros ingresos", [0] * 12, True)
    fila(ent, 12, "Total entradas de efectivo", [f"=SUM({c}6:{c}11)" for c in MESES], False, negrita=True)
    ent["B14"] = "Nota: los meses 1 y 2 no cobran ventas a crédito anteriores al tablero; escríbalas en la fila 9."
    ent["B14"].font = SUB

    # ---------------- Salidas ----------------
    sal = wb.create_sheet("Salidas")
    encabezado(sal, "Salidas de efectivo", "Pagos fijos en amarillo; compras y comisiones salen del % de ventas.")
    fila_meses(sal)
    fila(sal, 5, "Compras / costo de mercancía", [f"=Entradas!{c}5*Supuestos!$C$16" for c in MESES], False)
    fila(sal, 6, "Comisiones de venta y cobro", [f"=Entradas!{c}5*Supuestos!$C$17" for c in MESES], False)
    for r in (5, 6):
        for c in MESES: sal[f"{c}{r}"].font = VERDE
    fijos = [  # etiqueta, valor demo por mes (o lista)
        ("Nómina y honorarios", 42000),
        ("Renta", 15000),
        ("Luz, agua, internet y teléfono", 3500),
        ("Software y suscripciones", 900),
        ("Publicidad", 2000),
        ("Pago de créditos", 6500),
        ("Impuestos (IVA, ISR, IMSS; según su contador)", [9000, 9000, 9000, 18000] + [9000] * 8),
        ("Retiros del dueño", 10000),
        ("Otros gastos", [2000] * 11 + [14000]),
    ]
    for i, (et, v) in enumerate(fijos):
        vals = (v if isinstance(v, list) else [v] * 12) if demo else [0] * 12
        fila(sal, 7 + i, et, vals, True)
    fila(sal, 16, "Total salidas de efectivo", [f"=SUM({c}5:{c}15)" for c in MESES], False, negrita=True)
    if demo:
        sal["B18"] = "Ejemplo: abril paga ISR anual; diciembre incluye aguinaldo en 'Otros gastos'."
        sal["B18"].font = SUB

    # ---------------- Flujo ----------------
    flu = wb.create_sheet("Flujo")
    encabezado(flu, "Flujo de caja mes a mes", "No se edita: todo se calcula.")
    fila_meses(flu)
    fila(flu, 5, "Saldo al inicio del mes", ["=Supuestos!$C$7"] + [f"={MESES[i-1]}9" for i in range(1, 12)], False, total=False)
    fila(flu, 6, "(+) Entradas", [f"=Entradas!{c}12" for c in MESES], False)
    fila(flu, 7, "(−) Salidas", [f"=Salidas!{c}16" for c in MESES], False)
    fila(flu, 8, "Flujo neto del mes", [f"={c}6-{c}7" for c in MESES], False)
    fila(flu, 9, "Saldo al final del mes", [f"={c}5+{c}8" for c in MESES], False, total=False, negrita=True)
    fila(flu, 10, "Colchón mínimo", ["=Supuestos!$C$8"] * 12, False, total=False)
    for c in MESES:
        for r in (6, 7, 10): flu[f"{c}{r}"].font = VERDE
    flu["B11"] = "Semáforo"
    flu["B12"] = "Meses que aguanta el saldo con las salidas de este mes"
    flu["B13"] = "Mes bajo el colchón (auxiliar)"; flu["B13"].font = SUB
    for i, c in enumerate(MESES, start=1):
        flu[f"{c}11"] = f'=IF({c}9<0,"NEGATIVO",IF({c}9<{c}10,"BAJO","OK"))'
        flu[f"{c}11"].alignment = Alignment(horizontal="center"); flu[f"{c}11"].font = NEG
        flu[f"{c}12"] = f"=IF({c}7<=0,0,MAX({c}9,0)/{c}7)"; flu[f"{c}12"].number_format = "0.0"
        flu[f"{c}13"] = f"=IF({c}9<{c}10,{i},99)"; flu[f"{c}13"].font = SUB
    rng = f"C11:N11"
    flu.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"OK"'], fill=PatternFill("solid", fgColor="C6EFCE"), font=Font(name=F, bold=True, color="006100")))
    flu.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"BAJO"'], fill=PatternFill("solid", fgColor="FFEB9C"), font=Font(name=F, bold=True, color="9C5700")))
    flu.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=['"NEGATIVO"'], fill=PatternFill("solid", fgColor="FFC7CE"), font=Font(name=F, bold=True, color="9C0006")))
    flu.conditional_formatting.add("C9:N9", FormulaRule(formula=["C9<0"], font=Font(name=F, bold=True, color="C00000")))

    # ---------------- Tablero ----------------
    tab = wb.create_sheet("Tablero")
    tab.column_dimensions["A"].width = 2; tab.column_dimensions["B"].width = 40; tab.column_dimensions["C"].width = 22
    tab["B1"] = "=\"Tablero de flujo de caja · \"&Supuestos!C5"; tab["B1"].font = TIT
    tab["B2"] = '="12 meses desde "&TEXT(Supuestos!C6,"mmmm")&" "&YEAR(Supuestos!C6)'; tab["B2"].font = SUB
    kpis = [
        ("Saldo hoy", "=Supuestos!C7", MON),
        ("Saldo al mes 12", "=Flujo!N9", MON),
        ("Saldo más bajo del año", "=MIN(Flujo!C9:N9)", MON),
        ("Mes del saldo más bajo", "=INDEX(Flujo!C4:N4,MATCH(MIN(Flujo!C9:N9),Flujo!C9:N9,0))", "mmmm yyyy"),
        ("Primer mes bajo el colchón", '=IF(MIN(Flujo!C13:N13)=99,"Ninguno",INDEX(Flujo!C4:N4,MIN(Flujo!C13:N13)))', "mmmm yyyy"),
        ("Meses en BAJO", '=COUNTIF(Flujo!C11:N11,"BAJO")', "0"),
        ("Meses en NEGATIVO", '=COUNTIF(Flujo!C11:N11,"NEGATIVO")', "0"),
        ("Entradas totales 12 m", "=Entradas!O12", MON),
        ("Salidas totales 12 m", "=Salidas!O16", MON),
        ("Flujo neto 12 m", "=C12-C13", MON),
        ("Dinero extra necesario para no bajar del colchón", "=MAX(0,Supuestos!C8-C7)", MON),
    ]
    tab["B4"] = "Indicador"; tab["C4"] = "Valor"
    for c in ("B4", "C4"): tab[c].font = HDR; tab[c].fill = F_HDR
    for i, (et, f, fmt) in enumerate(kpis):
        r = 5 + i
        tab.cell(r, 2, et).font = NEGRO
        v = tab.cell(r, 3, f); v.number_format = fmt; v.font = NEG; v.alignment = Alignment(horizontal="right")
    tab["B17"] = "Lectura rápida"; tab["B17"].font = NEG
    tab["B18"] = ('=IF(C11>0,"Atención: el saldo queda NEGATIVO en "&C11&" mes(es). Revise pagos o cobranza de "&TEXT(C8,"mmmm")&".",'
                  'IF(C10>0,"El saldo baja del colchón en "&C10&" mes(es), desde "&TEXT(C9,"mmmm")&".","El saldo se mantiene sobre el colchón todo el año."))')
    tab["B18"].alignment = Alignment(wrap_text=True, vertical="top"); tab["B18"].font = NEG; tab.merge_cells("B18:C20")
    tab["B22"] = AVISO_FISCAL; tab["B22"].font = SUB
    tab["B23"] = AVISO_IA; tab["B23"].font = SUB

    cats = Reference(flu, min_col=C0, max_col=CN, min_row=4)
    lc = LineChart(); lc.title = "Saldo al final de cada mes vs. colchón"
    lc.add_data(Reference(flu, min_col=2, max_col=CN, min_row=9), from_rows=True, titles_from_data=True)
    lc.add_data(Reference(flu, min_col=2, max_col=CN, min_row=10), from_rows=True, titles_from_data=True)
    lc.set_categories(cats); lc.x_axis.number_format = MES; lc.y_axis.number_format = '$#,##0'
    lc.height, lc.width = 8, 22
    for sr, color, guion in zip(lc.series, ("1F4E79", "C00000"), ("solid", "dash")):
        sr.smooth = False
        sr.graphicalProperties.line.solidFill = color
        sr.graphicalProperties.line.width = 28575
        sr.graphicalProperties.line.dashStyle = guion
    bc = BarChart(); bc.title = "Entradas vs. salidas por mes"
    bc.add_data(Reference(flu, min_col=2, max_col=CN, min_row=6), from_rows=True, titles_from_data=True)
    bc.add_data(Reference(flu, min_col=2, max_col=CN, min_row=7), from_rows=True, titles_from_data=True)
    bc.set_categories(cats); bc.x_axis.number_format = MES; bc.y_axis.number_format = '$#,##0'
    bc.height, bc.width = 8, 22
    for ch in (lc, bc):
        ch.roundedCorners = False
        ch.legend.position = "b"; ch.legend.overlay = False
        ch.title.overlay = False
        ch.x_axis.delete = False; ch.y_axis.delete = False
    tab.add_chart(lc, "E4"); tab.add_chart(bc, "E21")

    wb.move_sheet("Tablero", offset=-4)                 # orden: Instrucciones, Tablero, Supuestos, ...
    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = False
    wb.active = 1 if demo else 0
    wb.save(salida)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    construir(False, out / "tablero-flujo-caja-plantilla.xlsx")
    construir(True, out / "tablero-flujo-caja-demo.xlsx")
    print("ok", out)
