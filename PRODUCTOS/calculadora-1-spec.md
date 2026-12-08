# Calculadora 1 · Días de cobro y dinero atrapado (spec para construir)

**Tarea:** H05-7 · **Fecha:** 2026-12-08 · **Elegida:** calculadora B de `PRODUCTOS/calculadoras-ideas.md` (primera recomendación). **Puente:** S3 tablero de flujo de caja, primer lugar de `NEGOCIO/ranking.md`.
**Entregable para construir:** `PRODUCTOS/calculadora-1/index.html` (un solo archivo, HTML + CSS + JS en línea).

> Elaborada con asistencia de inteligencia artificial. Esta especificación no ha sido revisada por una persona; Jorge la aprueba antes de construirla o publicarla.

---

## 1. Por qué esta calculadora

- Atiende el dolor "hay ventas, no hay efectivo", que es el mismo que vende S3.
- Fórmula simple y verificable a mano; pocos supuestos del usuario.
- Sin datos personales: todo se calcula en el navegador.
- Su resultado enseña el DSO, que es la primera pregunta del tablero de S3 ("¿cuándo entra el dinero?").

Descartadas por ahora: A (punto de equilibrio: más supuestos, requiere contenido de apoyo) y C (precio con IVA: competencia de cotizadores gratuitos alta).

## 2. Reglas técnicas (verificables)

1. **Un archivo** `index.html`. Sin frameworks, sin CDN, sin fuentes externas, sin imágenes externas.
2. **Sin red:** cero `fetch`, `XMLHttpRequest`, `WebSocket`, `<form action>` ni scripts de terceros.
3. **Sin almacenamiento:** no usar `localStorage`, `sessionStorage`, `document.cookie` ni IndexedDB. Los datos viven solo en la página.
4. **Sin analítica** de ningún tipo.
5. **Idioma:** `<html lang="es-MX">`. Moneda MX$, separador de miles con coma, dos decimales en pesos y un decimal en días.
6. **Accesible:** todos los campos con `<label>`; el resultado en `aria-live="polite"`; navegable con teclado; contraste AA.
7. **Imprimible:** `@media print` oculta el botón de "Pedir tablero" y deja el aviso y el resultado.
8. **Responsive:** una columna en móvil (≥ 320 px).

## 3. Textos de la página

**Título (H1):** ¿Cuántos días tarda su negocio en cobrar?

**Subtítulo:** Calcule cuánto dinero tiene atrapado en cuentas por cobrar y cuánto podría liberar si cobra más rápido. Toma un minuto.

**Aviso (arriba, visible sin desplazarse):**
> Calculadora elaborada con asistencia de inteligencia artificial. Resultado orientativo; no es asesoría fiscal, contable ni financiera, y no sustituye a su contador.

**Privacidad (bajo el formulario):**
> Sus datos se quedan en este navegador: no se guardan ni se envían a nadie.

## 4. Campos

Todos los montos en MX$ y **con IVA**, tal como aparecen en sus facturas a crédito y en su cuenta por cobrar. Usar la misma base en los dos montos evita errores en el DSO.

| # | Campo (etiqueta) | Tipo | Ayuda (texto bajo el campo) | Obligatorio | Valor por defecto | Rango |
|---|---|---|---|---|---|---|
| 1 | Periodo que quiere medir | select: Mes (30 días) · Trimestre (90) · Año (365) · Otro | "El periodo en que registró las ventas a crédito." | Sí | Mes | — |
| 1b | Días del periodo (solo si elige "Otro") | número entero | "Cuántos días cubre el periodo." | Sí si aplica | — | 1 a 366 |
| 2 | Ventas a crédito del periodo (MX$, con IVA) | número | "Solo lo vendido a crédito, no las de contado." | Sí | vacío | ≥ 0 (debe ser > 0 para calcular) |
| 3 | Saldo promedio de cuentas por cobrar (MX$, con IVA) | número | "Lo que le deben a la fecha. Si no lo tiene: (saldo al inicio + saldo al final) ÷ 2." | Sí | vacío | ≥ 0 |
| 4 | Meta de días para cobrar | número entero | "Cuántos días le gustaría tardar en cobrar. 30 es una referencia común; no es una garantía." | Sí | 30 | 1 a 365 |
| 5 | Costo anual de su dinero (%, opcional) | número | "Tasa anual de un crédito o de lo que le rinde su dinero. Si la deja vacía, no se calcula el costo." | No | vacío | 0 a 100 |

Botones: **Calcular** (principal) · **Limpiar** (vuelve a valores por defecto).

## 5. Fórmulas

Sea `V` = ventas a crédito, `C` = saldo promedio de CxC, `D` = días del periodo, `M` = meta de días, `T` = tasa anual (%).

1. Ventas diarias a crédito: `VD = V ÷ D`
2. Días promedio de cobro: `DSO = C ÷ VD` (redondear a 1 decimal)
3. Saldo "meta" de CxC: `CM = VD × M`
4. Dinero que se libera a la meta: `L = max(0, C − CM)`
5. Costo anual estimado (solo si hay T): `K = L × T ÷ 100`
6. Liberación por cada día de cobro menos: `dL = VD` (en MX$)
7. Semáforo: **verde** si `DSO ≤ M`; **ámbar** si `M < DSO ≤ 60`; **rojo** si `DSO > 60`.

Ejemplo de referencia (para probar): V = 90,000; C = 150,000; D = 30; M = 30; T = 12
→ VD = 3,000 · DSO = 50.0 · CM = 90,000 · L = 60,000 · K = 7,200 · dL = 3,000 · semáforo ámbar.

## 6. Textos de resultado

Se muestran en este orden, en un bloque con `aria-live`:

- **Encabezado:** Su negocio tarda **{DSO} días** en cobrar, en promedio.
- **Semáforo (texto, no solo color):** "Dentro de su meta de {M} días." / "Por encima de su meta de {M} días." / "Por encima de 60 días: conviene revisar su política de cobro."
- **Liberación:** Si cobra en {M} días, podría liberar aprox. **MX$ {L}** de efectivo.
- **Por día:** Cada día que reduzca su plazo de cobro libera aprox. **MX$ {dL}**.
- **Costo (solo si hay T):** El dinero atrapado le cuesta aprox. **MX$ {K} al año** a una tasa de {T} %.
- **Cuando L = 0:** "Ya cobra dentro de su meta; no hay efectivo por liberar con esta referencia."
- **Pie del resultado (y en la impresión):** "Resultado orientativo, calculado con asistencia de IA. No es asesoría fiscal, contable ni financiera."

Redondeo: pesos a enteros para mostrar (con separador de miles); DSO a 1 decimal.

## 7. Validaciones y mensajes

| Caso | Mensaje (bajo el campo afectado) | Comportamiento |
|---|---|---|
| Campo obligatorio vacío | "Capture este dato para calcular." | No calcula; enfoca el primer campo vacío. |
| Número negativo | "El valor no puede ser negativo." | No calcula. |
| Ventas = 0 | "Capture sus ventas a crédito del periodo. Con cero no se puede calcular el plazo de cobro." | No calcula. |
| Días fuera de rango (1–366 o 1–365 en meta) | "Use un número entre 1 y {máx}." | No calcula. |
| Tasa fuera de 0–100 | "La tasa debe estar entre 0 y 100." | No calcula. |
| DSO > 60 | Aviso en el semáforo (sección 6). | Calcula y muestra el aviso. |
| Tasa vacía | Sin mensaje. | Oculta la línea de costo anual. |
| Coma como decimal ("1,5") | "Use punto para decimales, sin separador de miles." | No calcula. (Decisión: no aceptar coma, para evitar errores de lectura.) |

Nota: el campo `type="number"` con `step="0.01"` y `min="0"` ayuda, pero la validación debe hacerse en JS (no confiar en el navegador).

## 8. Llamada a la acción (CTA)

Va después del resultado, con título y texto fijos (no dinámicos):

- **Título:** ¿Quiere ver este dinero en un tablero de 12 meses?
- **Texto:** Armamos un tablero de flujo de caja con sus datos: saldos mensuales, cobros pendientes y el primer mes que quedaría bajo su colchón. Servicio de nodo-ia, MX$2,800 + IVA (MX$3,248), 3 días hábiles. Anticipo de 50 % por transferencia SPEI y CFDI.
- **Botón (primario):** Pedir mi tablero de flujo de caja
  - Destino: `mailto:nodoiaexp@gmail.com?subject=Tablero%20de%20flujo%20de%20caja`
  - El asunto es fijo: no se incluye ningún dato del usuario en el enlace.
- **Enlace secundario:** Ver la plantilla gratis → la plantilla `PRODUCTOS/flujo-caja/tablero-flujo-caja-plantilla.xlsx` (la URL se define al publicar).
- **Aviso bajo el CTA:** Elaborado con asistencia de inteligencia artificial. Precio con IVA desglosado como arriba; no es asesoría fiscal ni contable. No se promete ningún ahorro ni resultado.

Reglas del CTA: sin contador de cupos, sin "oferta por tiempo limitado", sin "nuestro equipo", sin "revisado por una persona", sin testimonios ni cifras de resultados.

## 9. Pruebas de aceptación

Probar en navegador con los casos de la tabla. Resultados esperados:

1. Ejemplo de referencia (sección 5): DSO 50.0; L = MX$60,000; K = MX$7,200; dL = MX$3,000; ámbar.
2. V = 0 → mensaje de sección 7; no muestra resultado.
3. C = 200,000, V = 90,000, D = 30, M = 30 → DSO 66.7; L = MX$110,000; rojo con aviso de política de cobro.
4. Igual al caso 1 con M = 60 → CM = 180,000 > C → L = 0 y mensaje "Ya cobra dentro de su meta".
5. Igual al caso 1 con T vacía → sin línea de costo anual.
6. Periodo Año (D = 365) con V = 1,095,000 y C = 150,000 → VD = 3,000 → mismo DSO 50.0 y mismo L.
7. Sin red: la pestaña de red del navegador no muestra peticiones tras calcular.
8. Sin almacenamiento: tras calcular y recargar, los campos vuelven vacíos.
9. Impresión: el aviso y el resultado se ven; el botón CTA no.
10. Teclado: se llega a todos los campos y botones con Tab; el resultado se anuncia.

## 10. Pendientes antes de publicar (para Jorge)

- Aprobar esta especificación y la elección de calculadora B.
- Revisar la cifra de la sección 8 contra `ENTREGABLE.md` y `COBRO.md` antes de publicar.
- Verificar las referencias bibliográficas de `calculadoras-ideas.md` (Gitman y Zutter) en su edición en español; no se verificaron desde aquí. La calculadora no necesita citar la fuente en pantalla; si se cita, usar solo fuentes verificadas.
- Decidir dónde se publica la página (hospedaje propuesto: GitHub Pages, como S3). Su aviso de privacidad debe mencionar que la calculadora no recolecta datos; está en borrador en `NEGOCIO/legal/`.
- Confirmar que el correo de contacto `nodoiaexp@gmail.com` es el que Jorge quiere publicar en el CTA.

## 11. Qué no hace la calculadora

- No es asesoría fiscal, contable ni financiera; no calcula impuestos ni ISR.
- No guarda ni envía datos; no crea cuentas ni pide datos personales.
- No promete resultados ni ahorros; solo muestra el cálculo con los datos capturados.
- No toca temas de la zona excluida (CLAUDE.md): nada de costos de planta, OEE, paros ni mantenimiento industrial.
