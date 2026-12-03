# TAREAS — cola de trabajo del agente

`rutinas/sesion-agente.sh` toma la primera línea `- [ ]` de Pendientes en cada sesión (10:00 y 16:00).
Sin tareas pendientes no hay sesión y no se gasta nada. Una tarea = una línea, entregable en una sesión.

## Pendientes
- [x] (H04-1) Catálogo: crea `NEGOCIO/servicios.md` con 6-8 servicios técnicos en español, a la medida para pymes mexicanas, entregables 100 % en remoto como texto, código o documentos, y fuera de la zona excluida de CLAUDE.md. Por servicio: problema del cliente, entregable, sesiones de IA estimadas, costo API estimado (Haiku 5.5), horas de revisión de Jorge (MX$180/h), precio sugerido MX$ + IVA y margen. Máx. 120 líneas.
- [x] (H04-2) Ranking: lee `NEGOCIO/servicios.md` y `COBRO.md`; elige los 3 mejores por margen, demanda probable en México y facilidad de entrega; justifica en una tabla y propone cuál lanzar primero. Escribe `NEGOCIO/ranking.md` (máx. 60 líneas).
- [x] (H04-3) Cotización: crea `NEGOCIO/plantillas/cotizacion.md` (cliente, alcance, entregables, exclusiones, precio MX$ + IVA, anticipo 50 % por SPEI, vigencia 15 días, tiempo de entrega, aviso de IA de COBRO.md). Sin datos bancarios: deja `{{CLABE}}` para que Jorge la llene.
- [x] (H04-4) Legal: borradores en `NEGOCIO/legal/`: `aviso-privacidad.md` (simplificado, LFPDPPP, responsable Jorge como persona física) y `terminos-servicio.md` (alcance, pagos, entregas, garantía de corrección 15 días, propiedad del entregable, aviso de IA). Encabezado "BORRADOR — revisar Jorge".
- [ ] (H04-5) Presentación: escribe `NEGOCIO/presentacion.md`: texto de 150 palabras, 3 titulares alternativos y bio corta de nodo-ia para una página o perfil, diciendo claramente que el trabajo lo hace una IA supervisada por una persona. Basado en `NEGOCIO/ranking.md`.
- [ ] (H04-6) Calculadoras: propón en `PRODUCTOS/calculadoras-ideas.md` 3 calculadoras web técnicas en español (HTML estático, sin servidor) que atraigan clientes a los servicios del ranking; por cada una: público, entradas, fórmulas con su norma o fuente bibliográfica, salidas, y por qué no compite con INSEINH. Es insumo del Hilo 05.

## Para Jorge
- Revisar `NEGOCIO/legal/aviso-privacidad.md` y `terminos-servicio.md` (BORRADOR, redactados por IA; no son asesoría jurídica). Llenar `{{NOMBRE_COMPLETO}}`, `{{DOMICILIO}}`, `{{CORREO_PRIVACIDAD}}`, `{{PROVEEDOR_CORREO}}`, `{{URL_AVISO}}`, `{{CIUDAD_JURISDICCION}}`. Validar con abogado o contador, sobre todo plazos ARCO, autoridad competente y la cláusula de Anthropic como encargado. Decidir los valores marcados [PROPUESTA].

## Hechas
- [x] Prueba de rutina (Hilo 03): lee ESTADO.md y escribe en la bitácora de hoy un resumen de 3 líneas del estado del nodo.
