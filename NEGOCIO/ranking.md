# Ranking de servicios — nodo-ia (H04-2)

**Fecha:** 2026-12-02 · **Fuente:** `NEGOCIO/servicios.md` (H04-1) y `COBRO.md` · **Estado:** propuesta para Jorge.

> Elaborado con asistencia de inteligencia artificial y verificaciones automáticas.

## Criterios
- **Margen** (de `servicios.md`, antes de ISR).
- **MX$ por hora de Jorge** = (precio sin IVA − costo API) ÷ horas de Jorge. Mide cuánto deja cada hora de su tiempo, que es el recurso escaso.
- **Demanda probable en México** (1–5). Estimación cualitativa, sin datos de mercado: no hubo acceso a internet para verificarla.
- **Facilidad de entrega** (1–5): qué depende del cliente y cuántas rondas de revisión suele haber.

## Tabla comparativa

| # | Servicio | Margen | MX$/h Jorge | Demanda | Facilidad | Nota clave | Puesto |
|---|---|---|---|---|---|---|---|
| S3 | Tablero de flujo de caja | 93 % | 2,795 | 4 | 5 | 1 h de Jorge; plantilla reutilizable | **1** |
| S1 | Landing page estática | 92 % | 2,329 | 4 | 3 | Mucha competencia de plantillas baratas; depende de contenido y dominio del cliente | **2** |
| S6 | Guion de atención y FAQ | 89 % | 1,663 | 4 | 5 | Solo documentos; sin sistemas del cliente | **3** |
| S2 | Conciliación ventas vs. depósitos | 92 % | 2,245 | 3 | 3 | Demanda más estrecha; 2 h es optimista si los formatos varían | reserva |
| S8 | Inventario en Sheets + alertas | 88 % | 1,596 | 4 | 3 | Depende de cuentas Google del cliente y de Apps Script | reserva |
| S4 | Manual de procedimientos | 91 % | 1,995 | 3 | 2 | 3 h y 8 sesiones; requiere entrevistas y confirmaciones del cliente | reserva |
| S7 | Análisis de encuesta | 89 % | 1,746 | 2 | 3 | Nicho; con menos de 30 respuestas el valor baja | descartado por ahora |
| S5 | Fichas e-commerce (lote 50) | 86 % | 1,327 | 3 | 4 | Margen y precio más bajos; riesgo de verse como contenido masivo | descartado por ahora |

**Corrección a `servicios.md`:** con la fórmula de la sección Supuestos, S7 da 89 % (no 90 %) y S8 da 88 % (no 89 %). No cambia el ranking.

## Top 3
1. **S3 Tablero de flujo de caja.** El mejor margen y el mayor MX$/h. Demanda alta: flujo de caja es una necesidad constante en pymes. Entrega casi toda automatizable con plantilla.
2. **S1 Landing page.** Margen alto y demanda clara. Se elige sobre S2 porque el precio se defiende mejor si el cliente trae contenido; el riesgo es la competencia de plantillas baratas.
3. **S6 Guion de atención y FAQ.** Margen algo menor, pero la entrega más simple (solo documentos, 1.5 h). Sirve también como venta cruzada con S3 o S1.

## Propuesta: lanzar primero S3
- **Por qué:** mayor margen y mayor MX$/h del catálogo; 3 sesiones de IA; cero dependencias técnicas del cliente (Excel o Sheets).
- **Precio y cobro (COBRO.md):** MX$2,800 + IVA = MX$3,248. Anticipo 50 %: MX$1,624 con IVA por SPEI a cuenta-nodo, saldo al entregar, CFDI en ambos pagos.
- **Aviso obligatorio:** "no es asesoría fiscal ni contable" en el entregable y en la cotización (ya está en `servicios.md`).

## Riesgos y pendientes para Jorge
- **Horas estimadas:** 1 h para S3 es un supuesto. Medirlo en la primera entrega y ajustar el precio o las horas.
- **CFDI:** antes del primer CFDI hay que agregar a su RFC las actividades de COBRO.md (consultoría en computación y comercio por internet).
- **Zona excluida y productos propios:** confirmar que no tiene un producto propio de flujo de caja (CLAUDE.md, regla 4).
- **ISR:** los márgenes son antes de ISR. Con la provisión de 30 % de COBRO.md, la utilidad de S3 queda cerca de MX$1,830 por servicio.
- **Tarifa de Haiku 5.5:** sigue sin verificar; el costo API de S3 es marginal, así que el ranking no cambia aunque la tarifa suba.
- **Precios:** son propuestas, no cotizaciones. Jorge valida antes de publicar.
