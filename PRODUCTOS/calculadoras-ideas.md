# Calculadoras web técnicas — ideas (H04-6)

**Fecha:** 2026-12-04 · **Insumo de:** Hilo 05 (captación) y H05-7 (spec de la calculadora 1) · **Estado:** propuesta para Jorge.

> Elaborado con asistencia de inteligencia artificial y verificaciones automáticas. No es asesoría fiscal, contable ni financiera; los resultados son estimaciones orientativas.

## Criterios comunes
- **Formato:** un solo `index.html` con HTML, CSS y JavaScript en línea. Sin servidor, sin base de datos, sin cuentas.
- **Privacidad:** los datos se quedan en el navegador. No se guardan, no se envían y no usan analítica de terceros. Eso simplifica el aviso de privacidad (`NEGOCIO/legal/aviso-privacidad.md`).
- **Idioma y moneda:** español de México, MX$, IVA 16 %.
- **Aviso visible:** "Calculadora elaborada con asistencia de IA y verificaciones automáticas. Resultado orientativo, no sustituye a su contador." Va en la página y en el resultado impreso.
- **Puente a servicios:** cada calculadora termina con un botón que lleva a la cotización de S3 (tablero de flujo de caja), el servicio de mejor puesto en `NEGOCIO/ranking.md`.

---

## Calculadora A — Punto de equilibrio mensual

- **Público:** dueños de tiendas, restaurantes, talleres y servicios que no saben cuántas ventas necesitan para no perder dinero cada mes.
- **Entradas:**
  - Costos fijos mensuales (renta, nómina fija, servicios, software, seguros), en MX$.
  - Precio de venta promedio por unidad o por servicio, sin IVA, en MX$.
  - Costo variable por unidad (materia prima, comisión de venta, empaque, envío), en MX$.
  - Opcional: ventas actuales del mes, para ver la distancia al punto de equilibrio.
- **Fórmulas:**
  - Margen de contribución unitario: `MC = PV − CVU`.
  - Punto de equilibrio en unidades: `PE_u = CF ÷ MC`.
  - Punto de equilibrio en pesos: `PE_$ = CF ÷ (1 − CVU ÷ PV)`.
  - Margen de seguridad: `(Ventas actuales − PE_$) ÷ Ventas actuales`.
  - Fuente: Horngren, Datar y Rajan, *Contabilidad de costos: un enfoque gerencial* (Pearson; verificar edición en español).
- **Salidas:** unidades y pesos mínimos al mes; margen de seguridad en %; semáforo (rojo si PE_$ supera las ventas actuales); tabla de sensibilidad (±10 % en precio y costo variable).
- **Validaciones:** `PV > CVU` (si no, mensaje: "con este precio cada venta pierde dinero"); no permitir negativos; CF > 0.
- **Por qué no compite con INSEINH:** es finanzas básicas para comercio y servicios. No toca costos de planta, OEE, paros ni mantenimiento industrial.
- **Servicio que lleva:** S3 (tablero de flujo de caja), porque el punto de equilibrio es el primer paso del flujo mensual.

## Calculadora B — Días de cobro y dinero atrapado en cuentas por cobrar

- **Público:** pymes que venden a crédito (talleres, distribuidores pequeños, servicios profesionales, proveedores de empresas) y sienten que "hay ventas pero no hay efectivo".
- **Entradas:**
  - Saldo promedio de cuentas por cobrar del periodo, en MX$.
  - Ventas a crédito del periodo, en MX$ (sin IVA o con IVA, indicar cuál).
  - Días del periodo (30 para mes, 90 para trimestre, 365 para año).
  - Opcional: costo de financiamiento anual (%) para estimar el costo del dinero atrapado.
- **Fórmulas:**
  - Ventas diarias a crédito: `VD = Ventas a crédito ÷ días del periodo`.
  - Días promedio de cobro (DSO): `DSO = CxC ÷ VD`.
  - Dinero atrapado si el plazo baja a una meta (p. ej. 30 días): `Liberado = CxC − (VD × meta)`, si `CxC > VD × meta`.
  - Costo anual del dinero atrapado: `Liberado × tasa anual`.
  - Fuente: Gitman y Zutter, *Principios de administración financiera* (Pearson; verificar edición en español), capítulo de administración del capital de trabajo.
- **Salidas:** DSO en días; dinero que se podría liberar a la meta; costo anual estimado; recomendación de texto breve (p. ej. "cada 10 días de cobro menos libera MX$X").
- **Validaciones:** ventas a crédito > 0; si las ventas son 0, mensaje de captura; avisar si el DSO supera 60 días ("revise la política de cobro").
- **Por qué no compite con INSEINH:** es gestión de cobranza y capital de trabajo para negocios comerciales y de servicios; no hay componente técnico industrial.
- **Servicio que lleva:** S3 (tablero con saldo proyectado y cobros pendientes) y, como venta cruzada, S2 (conciliación de ventas contra depósitos).

## Calculadora C — Precio de venta con margen e IVA

- **Público:** prestadores de servicios, diseñadores, pequeños fabricantes y vendedores por internet que cotizan a ojo y no saben si ganan algo.
- **Entradas:**
  - Costo directo por unidad o por proyecto, en MX$ sin IVA (materiales, subcontratos, horas de trabajo a un costo por hora).
  - Horas trabajadas y costo por hora (opcional, para calcular el costo de mano de obra).
  - Margen objetivo sobre el precio de venta (%).
  - ¿Cobra IVA? (sí / no; por defecto sí, tasa 16 %).
  - Comisión de plataforma o de terminal (%, opcional).
- **Fórmulas:**
  - Costo total: `CT = costo directo + horas × costo por hora`.
  - Precio sin IVA con margen sobre precio: `P = CT ÷ (1 − margen − comisión)`.
  - Precio con IVA: `P_IVA = P × 1.16`.
  - Margen real comprobado: `(P − CT − comisión × P) ÷ P`.
  - Fuentes: tasa general de IVA en la Ley del Impuesto al Valor Agregado, art. 1 (vigente; verificar al publicar). Método de margen sobre precio: Horngren et al. (ver calculadora A).
- **Salidas:** precio sin IVA y con IVA; utilidad en MX$ y en %; advertencia si el margen real queda por debajo de 20 %; desglose en texto listo para copiar a una cotización.
- **Validaciones:** margen + comisión < 100 %; costos ≥ 0; mensaje claro si el margen es imposible.
- **Por qué no compite con INSEINH:** es un cotizador de servicios y productos de consumo o de oficina. No cotiza proyectos industriales (zona excluida de CLAUDE.md), y no debe usarse para ello.
- **Servicio que lleva:** plantilla de cotización `NEGOCIO/plantillas/cotizacion.md` y S3 como servicio de seguimiento financiero.

---

## Recomendación
- **Primera:** calculadora B (días de cobro). Es la que más se relaciona con el dolor de la pyme ("tengo ventas, no tengo efectivo"), la fórmula es simple y deja un puente natural a S3 y S2.
- **Segunda:** A (punto de equilibrio). Es la más buscada, pero tiene más supuestos del usuario; conviene después de tener un contenido de apoyo.
- **Tercera:** C (precio con margen e IVA). Útil para captación, aunque la competencia de cotizadores gratuitos es alta.

## Riesgos y pendientes para Jorge
- Verificar las ediciones bibliográficas en español y la tasa vigente de IVA antes de publicar.
- Los textos de salida no son asesoría fiscal ni financiera; el aviso debe ir en la página, no solo en el pie.
- Si una calculadora se usa para atraer clientes, la página debe tener el aviso de IA y el enlace al aviso de privacidad (BORRADOR en `NEGOCIO/legal/`).
- H05-7 especificará la calculadora elegida (propuesta: B).
