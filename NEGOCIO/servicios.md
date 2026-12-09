# Catálogo de servicios — nodo-ia (H04-1)

**Versión:** 2026-12-02 · **Estado:** borrador para el ranking (H04-2). Precios sin cerrar: los valida Jorge.

> Elaborado con asistencia de inteligencia artificial y verificaciones automáticas.

## Supuestos
- **Entrega:** 100 % remota. Cada entregable es texto, código o documento; no hay visitas ni hardware.
- **Zona excluida** (CLAUDE.md): ninguno de estos servicios toca automatización industrial, OEE, IoT/ESP32,
  SAP/MES/ERP industrial, mantenimiento industrial ni cotizaciones de proyectos industriales. Son para comercio,
  oficina y servicios.
- **Costo API (Haiku 5.5):** planeación de **US$0.10 por sesión de IA**. Es conservador: la sesión de 5 turnos de
  2026-12-01 costó US$0.0049 (`GASTO-API.csv`). Sin verificar la tarifa en la Console; si la tarifa real es mayor,
  el margen baja poco porque el costo de API es marginal frente a la mano de obra.
- **Tipo de cambio:** MX$18 por US$1 (supuesto; actualizar al cobrar).
- **Horas de Jorge:** revisión, ajustes y entrega, a MX$180/h (técnico guiado, `ESTADO.md`).
- **Precio:** base MX$ sin IVA. El total con IVA (16 %) va en la columna final.
- **Margen** = (precio sin IVA − costo API − costo de horas de Jorge) ÷ precio sin IVA. No incluye ISR, comisiones de
  cobro (SPEI = 0 %), tiempo de venta ni soporte posterior.

## Resumen

| # | Servicio | Sesiones IA | Costo API MX$ | Horas Jorge | Costo horas MX$ | Precio MX$ sin IVA | Precio MX$ con IVA | Margen |
|---|---|---|---|---|---|---|---|---|
| S1 | Landing page estática para pyme | 4 | 7.20 | 1.5 | 270 | 3,500 | 4,060 | 92 % |
| S2 | Conciliación de ventas contra depósitos | 6 | 10.80 | 2.0 | 360 | 4,500 | 5,220 | 92 % |
| S3 | Tablero de flujo de caja (Excel/Sheets) | 3 | 5.40 | 1.0 | 180 | 2,800 | 3,248 | 93 % |
| S4 | Manual de procedimientos administrativos | 8 | 14.40 | 3.0 | 540 | 6,000 | 6,960 | 91 % |
| S5 | Fichas de producto para e-commerce (lote 50) | 5 | 9.00 | 1.5 | 270 | 2,000 | 2,320 | 86 % |
| S6 | Guion de atención y respuestas frecuentes | 3 | 5.40 | 1.5 | 270 | 2,500 | 2,900 | 89 % |
| S7 | Análisis de encuesta de satisfacción | 5 | 9.00 | 2.0 | 360 | 3,500 | 4,060 | 90 % |
| S8 | Inventario con alertas de reorden (Sheets + Apps Script) | 6 | 10.80 | 2.5 | 450 | 4,000 | 4,640 | 89 % |

## Detalle

### S1. Landing page estática para pyme
- **Problema:** el negocio no tiene sitio o tiene uno que no se ve bien en celular y no aparece al buscar.
- **Entregable:** una página HTML/CSS responsive (sin servidor ni base de datos), formulario que abre correo (`mailto`),
  aviso de privacidad básico con enlace, metadatos para buscadores y guía de publicación en hosting económico.
- **Notas:** el cliente pone el dominio y el hosting. nodo-ia no revende hosting.

### S2. Conciliación de ventas contra depósitos
- **Problema:** las ventas del punto de venta o marketplace no cuadran con lo que entra al banco; la diferencia se
  revisa a mano cada mes.
- **Entregable:** script en Python que lee CSV de ventas y de estado de cuenta, cruza por fecha, monto y referencia,
  y genera un reporte de faltantes y sobrantes con su README.
- **Notas:** trabaja con archivos exportados por el cliente. No entra a bancas en línea ni usa credenciales del cliente.

### S3. Tablero de flujo de caja
- **Problema:** la pyme no sabe cuánto dinero le queda al mes después de pagos fijos y cobros pendientes.
- **Entregable:** libro de Excel o Google Sheets con hojas de supuestos, entradas, salidas, saldo proyectado a 12 meses,
  gráfico y guía de uso de una página.
- **Notas:** no es asesoría fiscal ni contable; el contador valida los rubros.

### S4. Manual de procedimientos administrativos
- **Problema:** los procesos de ventas, compras, cobranza o facturación viven en la cabeza de una persona.
- **Entregable:** documento (DOCX o Markdown) con objetivo, responsables, pasos, formatos y excepciones por proceso,
  más una lista de pendientes donde el cliente debe confirmar reglas.
- **Notas:** Jorge revisa la coherencia y las reglas que el cliente confirma. No es manual de seguridad industrial ni de
  mantenimiento de planta.

### S5. Fichas de producto para e-commerce (lote de 50)
- **Problema:** el catálogo tiene fichas vacías o copiadas del proveedor, con mala posición en buscadores.
- **Entregable:** 50 fichas en español (título, descripción de 80–120 palabras, atributos y palabras clave) en CSV o
  documento, a partir de datos que entrega el cliente.
- **Notas:** no se copian descripciones de otros sitios ni se hace scraping. No es spam: cada ficha es para un producto real
  del cliente y se revisa antes de publicar.

### S6. Guion de atención y respuestas frecuentes
- **Problema:** las mismas preguntas de clientes llegan una y otra vez y cada persona responde distinto.
- **Entregable:** 30–40 preguntas frecuentes con respuesta aprobada, tono de marca, guion de escalamiento a una persona
  y plantillas para correo o WhatsApp Business. Se entrega en documento.
- **Notas:** no es un bot ni una automatización de envíos masivos; el cliente decide cuándo y cómo usar cada respuesta.

### S7. Análisis de encuesta de satisfacción
- **Problema:** la pyme recolectó encuestas (Google Forms o papel capturado) y no sabe qué leer ni cómo presentarlo.
- **Entregable:** limpieza de datos, estadística descriptiva por pregunta, hallazgos y recomendaciones en un informe de
  5 páginas con gráficos (Python o Sheets).
- **Notas:** si hay menos de 30 respuestas, el informe lo dice y se limita a descripción.

### S8. Inventario con alertas de reorden
- **Problema:** la tienda se queda sin producto o compra de más porque el inventario está en cuadernos o en el aire.
- **Entregable:** libro de Google Sheets con catálogo, entradas y salidas, punto de reorden por producto y script de
  Apps Script que marca alertas por correo al responsable.
- **Notas:** comercio minorista. No es ERP ni integra con sistemas de planta. Cuenta de Google la pone el cliente.

## Próximos pasos
1. H04-2 (ranking): elegir los 3 mejores por margen, demanda probable en México y facilidad de entrega.
2. Jorge confirma el precio base y la tarifa real de Haiku 5.5 en la Console antes de publicar cualquier precio.
