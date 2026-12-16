# Mejoras a la página del tablero (H06-6)

Fuente: `PRODUCTOS/flujo-caja/sitio/cuerpo.html` (solo lectura; no se editó el HTML).
Objetivo: que un dueño de pyme entienda en 10 s qué recibe, cuánto cuesta y cómo pedirlo.
Cada cambio es texto exacto **antes → después**. Elaborado con asistencia de inteligencia artificial y verificaciones automáticas. Jorge decide qué cambios aplicar antes de publicar.

---

## 1. Titular (hero, `h1#t1`)

**Antes:**
> Entérate hoy de qué mes le va a faltar dinero a tu negocio

**Después:**
> Tu flujo de caja a 12 meses en Excel, armado con tus números

**Por qué:** el titular actual promete una predicción ("qué mes le va a faltar dinero") que no podemos garantizar. El nuevo dice qué recibe el cliente (Excel, 12 meses, sus datos) en la primera línea.

---

## 2. Párrafo de entrada (`p.sub`, bajo el titular)

**Antes:**
> **Qué es:** un archivo de Excel (abre también en Google Sheets) con lo que entra y lo que sale de tu negocio, mes por mes, durante los próximos 12 meses. Un semáforo pinta cada mes de verde, amarillo o rojo. Lo armamos con tus números en 3 días hábiles por **MX$2,800 + IVA**, pago único.

**Después:**
> Recibes un Excel con lo que entra y lo que sale de tu negocio durante 12 meses, y un semáforo que marca cada mes en verde, amarillo o rojo. Lo arma una IA con tus números en 3 días hábiles: **MX$2,800 + IVA**, pago único.

**Por qué:** el precio y el plazo quedan en las primeras dos líneas, antes de que el lector se canse. Se quita "Qué es:" y el paréntesis de Google Sheets (pasa a la sección "Qué recibes" y a la FAQ, donde ya está). La IA queda nombrada en la misma frase, en lugar de solo en el chip superior.

---

## 3. Botón principal (`a.boton` en `.cta`)

**Antes:**
> Ver precio y cómo pedirlo

**Después:**
> Pedir cotización

**Por qué:** es una acción concreta. El lector sabe qué pasa al hacer clic (llega a `#precio`, donde está el correo). Sigue apuntando a `href="#precio"`; no cambia el enlace.

---

## 4. Paso 1 de "Cómo funciona" (`ol.pasos`, primer `li`)

**Antes:**
> **Escríbenos**
> Te mandamos la cotización y un cuestionario corto: saldo de hoy, ventas de los últimos meses, cómo te pagan tus clientes y tus pagos fijos.

**Después:**
> **Escribe a nodoiaexp@gmail.com**
> Pon "Tablero" en el asunto y el giro de tu negocio. Te respondemos con la cotización y un cuestionario corto: saldo de hoy, ventas de los últimos meses, cómo te pagan tus clientes y tus pagos fijos.

**Por qué:** hoy "cómo pedirlo" está repartido entre la sección de precio y el paso 1 sin decir el correo ni el asunto en el paso donde el lector decide. Se unifica la instrucción. Nota: el correo ya aparece como texto en `#precio`; si se cambia de dirección, hay que actualizar las dos partes.

---

## 5. Ejemplo, conclusión de la familia Ramiro (`p.lectura`, segunda)

**Antes:**
> **Lo que decide Don Ramiro en enero:** mueve la compra a junio (o la paga a meses sin intereses). Con ese cambio, los 12 meses quedan en verde y no tiene que pedir prestado ni atrasar sueldos.

**Después:**
> **Lo que decide Don Ramiro en enero:** mueve la compra a junio (o la paga a meses sin intereses). En este ejemplo con cifras ficticias, ese cambio deja los 12 meses en verde. Es una ilustración, no un resultado garantizado.

**Por qué:** "no tiene que pedir prestado ni atrasar sueldos" es una promesa de resultado sobre un caso que no es real, y la regla de honestidad del proyecto no permite prometer resultados. El cambio conserva la lógica del ejemplo y deja claro que es ilustrativo.

---

## Otros hallazgos (no incluidos en los 5 cambios)

Estos puntos requieren decisión o confirmación de Jorge, o ya están en riesgo. No se cambiaron en el HTML.

1. **"Respondemos en un día hábil"** (bajo el botón de correo, `p.nota`). No encontré respaldo en `NEGOCIO/` ni en `PRODUCTOS/`. Confirmar que Jorge puede cumplirlo o quitarlo.
2. **"Solo pedimos totales mensuales"** (FAQ "¿Qué pasa con mis datos?"). Hay que contrastarlo con `aviso-privacidad.html` y con el cuestionario (`cuestionario.md`), que pide saldo, ventas, cobros y pagos fijos. Si el cuestionario pide más, la FAQ es falsa.
3. **"Ves el problema meses antes de que llegue"** (tarjeta "Semáforo de 12 meses"). Describe un beneficio, no un resultado medido. Sugerencia: "Cada mes queda en verde, amarillo o rojo, para ver con tiempo los meses justos."
4. **Orden de la página.** El ejemplo ocupa toda la pantalla de entrada y empuja "Qué recibes" y el precio hacia abajo. Para un lector de 10 s, conviene mover `#ejemplo` debajo de "Qué recibes". Es un cambio de estructura, no de texto; se propone para revisión.
5. **Sección "Hasta 2 escenarios"**, ejemplo "si contrato a alguien en marzo": coherente con ENTREGABLE, sin problema. Sin cambio.
6. **Garantía de 15 días** aparece en la página ("sin costo") y en ENTREGABLE.md; coincide con `objeciones.md` y `faq.md`. Sin cambio, pero el texto de la página omite "por errores del libro"; sería más preciso agregarlo.
