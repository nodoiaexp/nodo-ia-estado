# S3 · QA y entrega del tablero de flujo de caja

> Elaborado con asistencia de inteligencia artificial y verificaciones automáticas. No es asesoría fiscal ni contable.

Base: `ENTREGABLE.md`. Script: `PRODUCTOS/flujo-caja/qa_tablero.py` (solo biblioteca estándar).

## 1. Uso del script

```
python3 PRODUCTOS/flujo-caja/qa_tablero.py CLIENTE.xlsx [--escenario ESCENARIO.xlsx]
python3 PRODUCTOS/flujo-caja/qa_tablero.py PRODUCTOS/flujo-caja/tablero-flujo-caja-demo.xlsx --demo
```

- Salida: una línea por verificación 01–15 con `PASA`, `FALLA` o `AVISO`, y un resumen.
- Código de salida `1` si hay alguna `FALLA`: no se envía. `AVISO` se resuelve antes de enviar o se anota en la nota de hallazgos.
- **Límite conocido:** el script no recalcula fórmulas (no hay LibreOffice en el equipo). Revisa estructura, insumos y textos. Los saldos y el semáforo se verifican con la verificación 11 (recálculo) cuando haya un motor de cálculo disponible. Hasta entonces, esos valores se revisan con el cálculo a mano de la verificación 11.
- El script está pensado para el libro que genera `generar_tablero.py`. Si cambia el layout (celdas de Supuestos C5:C17, filas de Flujo), hay que ajustar el script.

## 2. Las 15 verificaciones

Estado: **P** = la corre el script; **A** = la corre el agente leyendo el libro o el cuestionario; **P+A** = ambos.

| # | Verificación | Criterio PASA | Quién | Si falla |
|---|---|---|---|---|
| 01 | Estructura | 6 hojas (Instrucciones, Tablero, Supuestos, Entradas, Salidas, Flujo); sin macros ni vínculos externos | P (V1) | No enviar; regenerar |
| 02 | Nombre del cliente | `Supuestos!C5` con el nombre real; no dice "Mi negocio" ni "(ficticio)" | P (V2) | Pedir el nombre al cliente |
| 03 | Mes de inicio y meses | `Supuestos!C6` es día 1; los 12 meses de `Entradas` y `Flujo` son consecutivos desde ese mes | P (V3) | Corregir fecha |
| 04 | Saldo inicial | Número ≥ 0; coincide con la respuesta del cuestionario (pregunta 1), redondeado | P+A (V4) | Confirmar con el cliente |
| 05 | Colchón mínimo | Número ≥ 0; coincide con la respuesta (pregunta de colchón) o con 1 mes de pagos fijos | P (V5) + A | Confirmar con el cliente |
| 06 | Crecimiento mensual | Entre −50 % y 50 %; si el cliente dijo 0 %, está en 0 % | P (V6) + A | Corregir o confirmar |
| 07 | **Cobranza suma 100 %** | `C11 + C12 + C13` = 100 %, cada uno entre 0 % y 100 % | P (V7) | No enviar hasta que sume 100 % |
| 08 | Compras y comisiones | Ambos ≥ 0 y suman menos de 100 % de las ventas | P (V8) | Corregir |
| 09 | Ventas 12 meses | Cada mes con número ≥ 0 o con fórmula; ningún mes vacío; si todo es 0, avisar | P (V9) + A | Pedir datos al cliente |
| 10 | Saldos encadenados | Saldo inicial de cada mes = saldo final del mes anterior; mes 1 toma `Supuestos!C7` | P (V10) | Restaurar fórmulas |
| 11 | Fórmulas y cálculo | Filas calculadas con fórmula, sin `#REF!`/`#VALUE!`/`#DIV/0!`; saldo final = saldo inicial + entradas − salidas en los 12 meses (recálculo) | P (V11) + A | Reconstruir desde la plantilla |
| 12 | Semáforo y meses críticos | Semáforo con `OK`, `BAJO` y `NEGATIVO`; `OK` solo si saldo ≥ colchón; los 3 meses críticos de la nota de hallazgos coinciden con el semáforo | P (V12) + A | Corregir nota o cifras |
| 13 | Escenarios | Sin escenario: no aplica. Con escenario: misma estructura de fórmulas que la base y nombre propio en `Supuestos!C5` | P (V13) | Rehacer copia |
| 14 | Avisos de IA y lenguaje | Aviso de IA en Instrucciones, Tablero y Supuestos; sin "revisado por una persona" ni "nuestro equipo": aviso = "elaborado con asistencia de IA y verificaciones automáticas" | P (V14) + A | Cambiar el texto |
| 15 | Datos sensibles y lo que nunca se pide | Sin CLABE, número de tarjeta, contraseña, e.firma ni datos del SAT en el libro, la nota o el correo; en el correo, la CLABE solo como `{{CLABE}}` | P (V15) + A | Quitar el dato |

Las verificaciones 04, 05, 06, 09, 11, 12 y 14 necesitan que el agente compare con el cuestionario o con la nota. El script no puede hacer esa comparación.

## 3. Orden de envío (lo hace el agente; Jorge solo confirma el envío)

1. Correr el script; resolver todas las `FALLA`.
2. Hacer el recálculo a mano de la verificación 11 para los 12 meses (saldo final, semáforo) y anotar el resultado.
3. Escribir la nota de hallazgos (`plantilla-hallazgos.md`), con los 3 meses críticos reales.
4. Preparar el correo (sección 4) y la guía (Anexo A) como archivos adjuntos o texto.
5. Confirmar que el anticipo está registrado en LIBRO.csv (lo registra Jorge). Sin anticipo, no se entrega.
6. Jorge envía el correo y, al cobrar el saldo, emite el CFDI.

## 4. Plantilla de correo de entrega

**Asunto:** Su tablero de flujo de caja: {{NOMBRE_NEGOCIO}}

Hola {{NOMBRE_CONTACTO}}:

Le envío su tablero de flujo de caja, armado con los datos que nos compartió.

Adjuntos:
1. `{{NOMBRE_ARCHIVO}}.xlsx`: libro de Excel, abre también en Google Sheets. Sin macros. Empiece por la hoja **Instrucciones**.
2. `nota-hallazgos-{{NOMBRE_ARCHIVO}}.pdf`: una página con los tres meses más ajustados del periodo, su causa y tres acciones posibles.
3. Guía de uso (15 minutos al mes), también en el libro, hoja Instrucciones.

**Qué encontramos, en breve:** {{RESUMEN_UNA_FRASE_DE_HALLAZGOS}}. Es una estimación con los datos que nos dio; cambia en cuanto cambian sus ventas, cobros o pagos.

**Sobre el trabajo:** este tablero fue elaborado con asistencia de inteligencia artificial y verificaciones automáticas. No es asesoría fiscal ni contable; si tiene dudas sobre impuestos, consulte a su contador. Si encontramos un error en el libro o en los datos que capturamos, lo corregimos sin costo durante 15 días a partir de esta entrega, según nuestros términos de servicio.

**Dudas:** responda a este correo con su pregunta y la hoja o celda a la que se refiere.

**Pago del saldo:** precio del servicio MX$3,248 con IVA (MX$2,800 + IVA MX$448). Anticipo de 50 % recibido: MX$1,624. Saldo pendiente: **MX$1,624 con IVA incluido**. Transferencia SPEI a {{CLABE}}, a nombre de {{TITULAR_CUENTA}}. Le enviaremos CFDI por cada pago.

Atentamente,
{{NOMBRE_COMPLETO}}
nodo-ia · {{CORREO_PRIVACIDAD}}

---
*Este correo y sus adjuntos: elaborados con asistencia de inteligencia artificial y verificaciones automáticas.*

> Antes de enviar: quitar las llaves `{{ }}` y el bloque de pago si el anticipo aún no está registrado.

## Anexo A · Guía de uso (15 minutos al mes)

**Antes de empezar:** tenga a la mano su saldo de bancos y caja del día, y sus ventas del mes que cerró.

1. **Supuestos (5 min).** Cambie solo las celdas amarillas:
   - Saldo en bancos y caja al inicio del mes del tablero.
   - Colchón mínimo que quiere mantener.
   - Qué porcentaje le pagan de contado, a 30 días y a 60 días. Deben sumar 100 %; si no suman, el libro lo marca.
   - Compras y comisiones como porcentaje de sus ventas.
2. **Entradas (5 min).** Escriba las ventas reales del mes que cerró. Los meses siguientes se calculan solos. Si tiene cobros de ventas anteriores al tablero, escríbalos en la fila de cuentas por cobrar previas.
3. **Salidas (3 min).** Escriba sus pagos fijos del mes en los 9 renglones con su nombre (nómina, renta, servicios, software, publicidad, créditos, impuestos, retiros, otros). Use los pagos grandes del año (aguinaldo, ISR anual, seguros) en el mes en que los paga.
4. **Tablero (2 min).** Revise el saldo de hoy, el saldo más bajo, el semáforo y la lectura rápida. El semáforo significa:
   - **OK:** el saldo cubre el colchón.
   - **BAJO:** el saldo está por debajo del colchón.
   - **NEGATIVO:** el saldo es menor que cero; revise pagos o cobranza de ese mes.
5. **Guarde una copia** con el mes en el nombre, por ejemplo `flujo-2027-03.xlsx`.

**Reglas:**
- No escriba sobre fórmulas (celdas sin color amarillo). Si algo no cuadra, escríbanos.
- No use macros; el libro no las necesita.
- Esta guía y el libro los preparó un sistema de inteligencia artificial. El tablero es una estimación, no una contabilidad.

**Dudas:** responda al correo de entrega. Sin videollamada.

---
*Guía elaborada con asistencia de inteligencia artificial y verificaciones automáticas.*

## Última corrida (2026-12-16, sesión H07-1)

Comandos: `qa_tablero.py --demo` sobre `tablero-flujo-caja-demo.xlsx` y `qa_tablero.py` sobre `tablero-flujo-caja-plantilla.xlsx`.

**Demo** (código de salida 0): `Resumen: 14 pasan, 0 fallan, 1 avisos de 15`.
Solo AVISO en la 11 (262 fórmulas sin valor calculado; saldos y semáforo no verificados numéricamente).

**Plantilla** (código de salida 1): `Resumen: 12 pasan, 1 fallan, 2 avisos de 15`.
- FALLA 02: nombre del cliente sigue "Mi negocio". Esperado en la plantilla; bloquea el envío hasta llenar el nombre real.
- AVISO 04: saldo inicial 0, confirmar con el cliente.
- AVISO 11: 273 fórmulas sin valor calculado (mismo límite que en el demo).

**Verificación 11 (AVISO), qué significa:**
1. El script comprobó que las fórmulas existen y no tienen errores visibles, pero el archivo no trae valores calculados.
2. Por eso no pudo confirmar saldos ni semáforo; eso requiere recalcular con LibreOffice o revisar a mano.
3. No es una falla del tablero. Antes de entregar a un cliente real, el recálculo debe quedar en PASA o revisarse a mano.

## Pendientes antes de la primera entrega real
- Primera corrida del script: hecha el 2026-12-16 (ver "Última corrida"). Demo sin fallas; plantilla con la falla esperada del nombre.
- Recálculo numérico (verificación 11): requiere LibreOffice o un motor de fórmulas; hoy no está instalado.
- `plantilla-hallazgos.md` (H05-4) para el adjunto de la nota.
