# S3 · Primer cliente, paso a paso (del "me interesa" a la entrega)

> Elaborado con asistencia de inteligencia artificial y verificaciones automáticas. No es asesoría fiscal ni contable. Base: `ENTREGABLE.md`, `qa-entrega.md`, `faq.md`.

## Reparto de roles

- **Agente (IA):** prepara mensajes, cotización, nota de hallazgos y libro; corre las verificaciones.
- **Jorge:** envía desde su cuenta, registra el anticipo en `LIBRO.csv` y cobra (SPEI + CFDI). Sin llamadas (decisión 2026-12-05).
- Solo se escribe a quien pidió información; sin listas compradas ni envíos masivos.

## Paso 0 · "Me interesa" (llega por respuesta a publicación o mensaje directo)

Agente: confirma que pidió información y anota giro y ciudad en `prospectos.md` (sin datos de contacto de más).

Mensaje para Jorge (su cuenta); adjuntar `cuestionario.md`:
> Hola {{NOMBRE_CONTACTO}}, gracias por escribir. Le envío un cuestionario corto (unos 10 minutos) para entender cómo entran y salen sus pagos. Con eso armamos un tablero de flujo de caja en Excel. No pedimos contraseñas ni accesos a su banco ni al SAT. Lo prepara una IA con verificaciones automáticas.

## Paso 1 · Enviar cuestionario

Agente: entrega `cuestionario.md` sin cambios. Si el prospecto pide algo fuera de alcance (contabilidad, conexión bancaria, presupuestos industriales), responde con la frase de `objeciones.md` correspondiente y no cotiza.

Jorge envía el cuestionario. Espera la respuesta; no hay seguimiento antes de 3 días.

## Paso 2 · Cotización

Agente: llena `NEGOCIO/plantillas/cotizacion.md` con los datos del cliente. Precio: MX$2,800 + IVA (IVA MX$448) = **MX$3,248**. Anticipo 50 % = MX$1,624 por SPEI. Vigencia 15 días naturales. Incluye aviso de IA. Marca los campos de Jorge (nombre, RFC) como pendientes.

Mensaje para Jorge (adjuntar la cotización preparada por el agente; Jorge solo completa sus datos fiscales):
> Hola {{NOMBRE_CONTACTO}}, gracias por sus respuestas. Le adjunto la cotización del tablero de flujo de caja:
> - Precio: MX$2,800 + IVA (MX$448) = **MX$3,248**. Pago: anticipo 50 % (MX$1,624) al aceptar; saldo MX$1,624 al entregar. CFDI por cada pago.
> - Entrega: 3 días hábiles después del anticipo y los datos completos. Incluye libro de Excel, nota de hallazgos y guía de uso; dudas por correo.
> - Garantía: 15 días naturales para corregir errores del libro (ver términos de servicio). Vigencia de la cotización: 15 días.
> Lo elabora una IA con verificaciones automáticas; no es asesoría fiscal ni contable. ¿Le hace sentido? Si acepta, le envío los datos para el anticipo.

## Paso 3 · Confirmar anticipo

Agente: solo después de que Jorge confirme que recibió el anticipo y lo registró en `LIBRO.csv`, arranca el trabajo. Sin anticipo no se empieza ni se entrega (`qa-entrega.md`, sección 3).

Mensaje para Jorge:
> Hola {{NOMBRE_CONTACTO}}, recibimos su aceptación. Para iniciar, transfiera MX$1,624 (IVA incluido) por SPEI a {{CLABE}}, a nombre de {{TITULAR_CUENTA}}, con la referencia {{FOLIO}}. Le enviaremos el CFDI con sus datos fiscales; si aún no los tenemos, envíelos. Al llegar el pago le confirmamos.

Jorge registra el anticipo en `LIBRO.csv`. Si no llega, no se inicia y se anota en `prospectos.md`.

## Paso 4 · Pedir datos faltantes

Agente: revisa las respuestas contra las verificaciones 04, 05, 06 y 09 de `qa-entrega.md`. Si falta algo (saldo, ventas de algún mes, cobranza que no suma 100 %, pagos fijos sin rubro), pide solo ese dato.

Mensaje para Jorge:
> Hola {{NOMBRE_CONTACTO}}, para completar su tablero nos falta: {{DATO_FALTANTE_1}}; {{DATO_FALTANTE_2}}. Puede contestar con una estimación o escribir "no sé". Gracias.

Si pide algo no incluido (p. ej. conexión a su banco), responde que no es parte del servicio y que se cotiza aparte.

## Paso 5 · Entrega

Agente: corre `python3 PRODUCTOS/flujo-caja/qa_tablero.py` y el recálculo manual de la verificación 11; escribe la nota de hallazgos (`plantilla-hallazgos.md`); prepara el correo de `qa-entrega.md` sección 4 con el bloque de pago **sin** datos reales (`{{CLABE}}` se sustituye solo al enviar). Si hay `FALLA`, no se envía.

Jorge envía el correo desde su cuenta, con adjuntos (libro .xlsx, nota de hallazgos .pdf). Pago del saldo: MX$1,624 con IVA por SPEI; CFDI al cobrar.

Mensaje (cuerpo del correo; el texto completo está en `qa-entrega.md`):
> Hola {{NOMBRE_CONTACTO}}, le envío su tablero de flujo de caja y su nota de hallazgos. Empiece por la hoja Instrucciones. Es una estimación con los datos que nos dio. Este trabajo fue elaborado con asistencia de inteligencia artificial y verificaciones automáticas; no es asesoría fiscal ni contable.

## Paso 6 · Seguimiento a 7 días

Agente: prepara; Jorge envía a los 7 días naturales de la entrega, solo si no hubo respuesta.

Mensaje para Jorge:
> Hola {{NOMBRE_CONTACTO}}, ¿pudo abrir el tablero? Si tiene dudas sobre alguna hoja o celda, respóndame con la pregunta. Las correcciones de errores del libro son sin costo durante 15 días a partir de la entrega.

Si no responde, no se insiste; se anota en `prospectos.md`.

## Checklist antes de cada envío

Aviso de IA · IVA desglosado · sin promesas de ahorro · sin "nuestro equipo" ni "revisado por una persona" · sin datos sensibles (CLABE solo como `{{CLABE}}`) · anticipo registrado antes de empezar.

## Pendientes que afectan este flujo

- Garantía: `faq.md` dice "datos mal capturados" y `terminos-servicio.md` §6.2 excluye datos incorrectos del cliente. Hasta resolver H06-2, los mensajes no prometen corregir datos del cliente.
- Cancelación (`terminos-servicio.md` §9, decidido 2026-12-19): antes de la entrega se devuelve el anticipo completo por SPEI en máx. 10 días hábiles; después de entregar no hay devolución, aplica la garantía de 15 días.
