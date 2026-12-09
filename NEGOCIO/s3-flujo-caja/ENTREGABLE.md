# S3 · Tablero de flujo de caja — definición del entregable (Hilo 05, 2026-12-04)

**Precio:** MX$2,800 + IVA = **MX$3,248**. Anticipo 50 % (MX$1,624) por SPEI a cuenta-nodo; saldo al entregar. CFDI en ambos pagos (requiere alta de actividades en el RFC de Jorge antes del primer CFDI).
**Tiempo de entrega:** 3 días hábiles desde que llegan anticipo + datos completos.
**Base técnica:** `PRODUCTOS/flujo-caja/` (plantilla, demo y generador). Fuente del generador: PC Ubuntu `~/nodo-ia-admin/producto-s3/generar_tablero.py`.

> Elaborado por un sistema de inteligencia artificial con verificaciones automáticas. No es asesoría fiscal ni contable.

## Qué recibe el cliente
1. **Libro de Excel (.xlsx) armado con sus datos**, que abre también en Google Sheets. Sin macros. Hojas:
   - **Instrucciones**: uso en 15 min al mes, colores, avisos.
   - **Tablero**: saldo hoy, saldo al mes 12, saldo más bajo y su mes, primer mes bajo el colchón, meses en BAJO/NEGATIVO, totales, dinero extra necesario, lectura rápida en una frase y 2 gráficas (saldo vs. colchón; entradas vs. salidas).
   - **Supuestos**: mes de inicio, saldo inicial, colchón, crecimiento, % de cobranza contado/30/60 días (validado a 100 %), % de compras y comisiones.
   - **Entradas**: ventas por mes, cobranza calculada, cuentas por cobrar previas, préstamos, otros ingresos.
   - **Salidas**: compras y comisiones (% de ventas) + 9 renglones fijos (nómina, renta, servicios, software, publicidad, créditos, impuestos, retiros, otros) con los nombres que use el cliente.
   - **Flujo**: saldo inicial/final por mes, semáforo OK/BAJO/NEGATIVO, meses que aguanta el saldo.
2. **Hasta 2 escenarios** en el mismo libro si el cliente los pide (p. ej. "ventas −15 %" o "contratar a una persona en marzo"): copia de la hoja Supuestos/Entradas/Salidas en un segundo archivo.
3. **Nota de hallazgos (1 página, PDF o correo):** los 3 meses críticos, qué los causa y 3 acciones posibles (cobranza, calendario de pagos, colchón). Sin opiniones fiscales.
4. **Guía de uso** escrita paso a paso (15 min al mes) y dudas por correo. Sin videollamada: Jorge no revisa ni explica (decisión 2026-12-05).
5. **15 días de correcciones** sobre errores del libro o datos mal capturados (términos de servicio).

## Qué entrega el cliente (cuestionario de levantamiento, `NEGOCIO/s3-flujo-caja/cuestionario.md`)
- Saldo actual en bancos y caja (un número total; no estados de cuenta completos si no quiere).
- Ventas de los últimos 6–12 meses (totales mensuales) o su estimación.
- Cómo cobra: % contado / 30 / 60 días; cuentas por cobrar actuales y cuándo espera cobrarlas.
- Pagos fijos mensuales por rubro y pagos grandes conocidos (aguinaldo, ISR anual, seguros, equipo).
- Créditos vigentes: pago mensual y fecha de término.
- Colchón que le daría tranquilidad (si no sabe: 1 mes de pagos fijos).
**Nunca pedimos:** contraseñas de banca, accesos al SAT, e.firma, ni CLABE de terceros.

## Proceso interno (~20 min de Jorge, 3 sesiones de IA)
| Paso | Quién | Tiempo |
|---|---|---|
| 1. Cotización (`plantillas/cotizacion.md`) + cuestionario | IA prepara, Jorge envía | 10 min Jorge |
| 2. Anticipo recibido → registrar en LIBRO | Jorge (aviso) | 2 min |
| 3. Captura de datos en plantilla + escenarios | IA (sesión) | — |
| 4. Nota de hallazgos | IA (sesión) | — |
| 5. Verificaciones automáticas (`qa_tablero.py` + `qa-entrega.md`) y correo de entrega listo | agente | — |
| 5b. Envío del correo (solo porque requiere su cuenta; no revisa el contenido) | Jorge | 3 min |
| 6. Guía de uso (plantilla fija) | agente | 0 min |
| 7. Cobro del saldo + CFDI | Jorge | 5 min |
Medir las horas reales de Jorge en la primera entrega y ajustar precio u horas (ranking H04-2).

## Fuera de alcance
Contabilidad, declaraciones, conciliación bancaria (es S2), presupuestos de proyectos industriales (zona INSEINH), conexión a bancos o a sistemas del cliente, actualización mensual (se puede cotizar aparte: MX$600 + IVA por mes, propuesta).

## Cómo se muestra (demo)
`PRODUCTOS/flujo-caja/tablero-flujo-caja-demo.xlsx`: "Papelería y Regalos La Esquina", negocio **ficticio**. Historia del demo: arranca con MX$120,000, colchón MX$60,000; en abril el ISR anual lo baja a MX$56,650 (semáforo BAJO) y cierra diciembre en MX$107,950. Sirve para enseñar en 1 minuto qué ve el dueño.
`PRODUCTOS/flujo-caja/tablero-flujo-caja-plantilla.xlsx`: versión vacía, **gratis** como imán de clientes (ver `CAPTACION.md`).
