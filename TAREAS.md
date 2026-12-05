# TAREAS — cola de trabajo del agente

`rutinas/sesion-agente.sh` toma la primera línea `- [ ]` de Pendientes en cada sesión (10:00 y 16:00).
Sin tareas pendientes no hay sesión y no se gasta nada. Una tarea = una línea, entregable en una sesión.

## Pendientes
- [x] (H04-1) Catálogo: crea `NEGOCIO/servicios.md` con 6-8 servicios técnicos en español, a la medida para pymes mexicanas, entregables 100 % en remoto como texto, código o documentos, y fuera de la zona excluida de CLAUDE.md. Por servicio: problema del cliente, entregable, sesiones de IA estimadas, costo API estimado (Haiku 5.5), horas de revisión de Jorge (MX$180/h), precio sugerido MX$ + IVA y margen. Máx. 120 líneas.
- [x] (H04-2) Ranking: lee `NEGOCIO/servicios.md` y `COBRO.md`; elige los 3 mejores por margen, demanda probable en México y facilidad de entrega; justifica en una tabla y propone cuál lanzar primero. Escribe `NEGOCIO/ranking.md` (máx. 60 líneas).
- [x] (H04-3) Cotización: crea `NEGOCIO/plantillas/cotizacion.md` (cliente, alcance, entregables, exclusiones, precio MX$ + IVA, anticipo 50 % por SPEI, vigencia 15 días, tiempo de entrega, aviso de IA de COBRO.md). Sin datos bancarios: deja `{{CLABE}}` para que Jorge la llene.
- [x] (H04-4) Legal: borradores en `NEGOCIO/legal/`: `aviso-privacidad.md` (simplificado, LFPDPPP, responsable Jorge como persona física) y `terminos-servicio.md` (alcance, pagos, entregas, garantía de corrección 15 días, propiedad del entregable, aviso de IA). Encabezado "BORRADOR — revisar Jorge".
- [x] (H04-5) Presentación: escribe `NEGOCIO/presentacion.md`: texto de 150 palabras, 3 titulares alternativos y bio corta de nodo-ia para una página o perfil, diciendo claramente que el trabajo lo hace una IA supervisada por una persona. Basado en `NEGOCIO/ranking.md`.
- [x] (H04-6) Calculadoras: propón en `PRODUCTOS/calculadoras-ideas.md` 3 calculadoras web técnicas en español (HTML estático, sin servidor) que atraigan clientes a los servicios del ranking; por cada una: público, entradas, fórmulas con su norma o fuente bibliográfica, salidas, y por qué no compite con INSEINH. Es insumo del Hilo 05.

- [x] (H05-1) Cuestionario: lee `NEGOCIO/s3-flujo-caja/ENTREGABLE.md` y escribe `NEGOCIO/s3-flujo-caja/cuestionario.md`: 12-15 preguntas para el cliente del tablero (saldo, ventas 6-12 meses, cobranza contado/30/60, pagos fijos, pagos grandes, créditos, colchón), lenguaje de dueño de negocio, con ejemplo de respuesta; aviso de que nunca se piden contraseñas, SAT ni e.firma. Máx. 70 líneas.
- [ ] (H05-2) Mensajes: lee `NEGOCIO/s3-flujo-caja/CAPTACION.md` y escribe `NEGOCIO/s3-flujo-caja/mensajes.md`: 3 variantes de WhatsApp personal (≤60 palabras), 1 publicación Facebook/LinkedIn (≤150), 1 mensaje a contador, 1 respuesta para quien pide la plantilla gratis y 1 seguimiento a 7 días. Todos con aviso de IA; sin presión ni promesas de ahorro. Cada mensaje explica el servicio en una frase con un ejemplo concreto como el de la página (taquería ficticia: compra de refrigerador en marzo pone ese mes en rojo; moverla a junio deja todo en verde) e incluye el enlace https://nodoiaexp.github.io. Nada industrial (zona INSEINH). Vender como servicio automatizado con IA y verificaciones automáticas: nunca decir "revisado por una persona", "nuestro equipo" ni videollamada.
- [ ] (H05-3) QA y entrega: escribe `NEGOCIO/s3-flujo-caja/qa-entrega.md`: lista de 15 verificaciones antes de enviar el tablero (cobranza suma 100 %, saldo inicial, meses, semáforo, escenarios, avisos, nombre del cliente) y plantilla de correo de entrega con la nota de hallazgos. Basado en `ENTREGABLE.md`. Las verificaciones deben poder correrlas el agente o un script (Jorge no revisa); incluye la guía de uso escrita.
- [ ] (H05-4) Hallazgos: crea `NEGOCIO/s3-flujo-caja/plantilla-hallazgos.md` (1 página: 3 meses críticos, causa, 3 acciones de cobranza/pagos/colchón, sin opiniones fiscales) y llénala como ejemplo con el demo de `ENTREGABLE.md` (La Esquina: abril MX$56,650 por ISR anual, cierre MX$107,950).
- [ ] (H05-5) FAQ: escribe `NEGOCIO/s3-flujo-caja/faq.md` con 10 preguntas y respuestas cortas de dueños de pyme sobre el tablero (precio, IVA, CFDI, datos, Google Sheets, qué pasa después, IA). Coherente con `ENTREGABLE.md` y `NEGOCIO/legal/terminos-servicio.md`.
- [ ] (H05-6) Giros: escribe `PRODUCTOS/flujo-caja/escenarios-giros.md` con supuestos realistas para 3 negocios ficticios (restaurante, despacho de servicios, tienda en línea): saldo inicial, colchón, ventas por mes ene-dic, % cobranza 0/30/60, % compras y comisiones, pagos fijos por rubro. Tablas Markdown. Servirán para demos extra.
- [ ] (H05-7) Producto 2: con `PRODUCTOS/calculadoras-ideas.md` y `NEGOCIO/ranking.md`, especifica en `PRODUCTOS/calculadora-1-spec.md` la mejor calculadora web (HTML estático) que lleve clientes al tablero: campos, fórmulas, textos, validaciones y llamada a la acción. Lista para que un hilo la construya.
- [ ] (H05-8) Revisión: lee BITACORA de esta semana y `NEGOCIO/s3-flujo-caja/`; escribe en "Para coordinador" de TAREAS.md 3-5 notas: incoherencias entre documentos, huecos de la oferta y qué tareas siguen. Máx. 15 líneas.

## Para Jorge
- Revisar `NEGOCIO/legal/aviso-privacidad.md` y `terminos-servicio.md` (BORRADOR, redactados por IA; no son asesoría jurídica). Llenar `{{NOMBRE_COMPLETO}}`, `{{DOMICILIO}}`, `{{CORREO_PRIVACIDAD}}`, `{{PROVEEDOR_CORREO}}`, `{{URL_AVISO}}`, `{{CIUDAD_JURISDICCION}}`. Validar con abogado o contador, sobre todo plazos ARCO, autoridad competente y la cláusula de Anthropic como encargado. Decidir los valores marcados [PROPUESTA].

## Para coordinador
Notas del agente para el coordinador del proyecto (dudas, incoherencias, propuestas de tareas). El reporte diario las cuenta. El coordinador las marca [x] al atenderlas.

## Hechas
- [x] Prueba de rutina (Hilo 03): lee ESTADO.md y escribe en la bitácora de hoy un resumen de 3 líneas del estado del nodo.
