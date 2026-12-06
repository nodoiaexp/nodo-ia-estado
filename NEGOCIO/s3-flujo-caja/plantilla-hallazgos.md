# Nota de hallazgos · S3 Tablero de flujo de caja

> Elaborado por un sistema de inteligencia artificial con verificaciones automáticas. No es asesoría fiscal ni contable; cualquier tema de impuestos se revisa con su contador.

**Plantilla (llene los {{campos}} con el tablero del cliente).**

## Cliente y periodo
- Negocio: {{NOMBRE_NEGOCIO}} · Periodo del tablero: {{MES_INICIO}} a {{MES_FIN}} · Colchón: MX$ {{COLCHON}}
- Lectura rápida (de la hoja Tablero): {{UNA_FRASE}}

## 1. Tres meses críticos
| Mes | Saldo al cierre (MX$) | Margen vs. colchón (MX$) | Semáforo |
|---|---|---|---|
| {{MES_1}} | {{SALDO_1}} | {{MARGEN_1}} | {{SEMAFORO_1}} |
| {{MES_2}} | {{SALDO_2}} | {{MARGEN_2}} | {{SEMAFORO_2}} |
| {{MES_3}} | {{SALDO_3}} | {{MARGEN_3}} | {{SEMAFORO_3}} |

Criterio: los tres meses con menor saldo al cierre (o con margen más bajo sobre el colchón).

## 2. Causa de cada mes
- **{{MES_1}}:** {{CAUSA_1}}
- **{{MES_2}}:** {{CAUSA_2}}
- **{{MES_3}}:** {{CAUSA_3}}

Describir solo lo que muestra el libro (entradas, salidas, pagos fijos, cobranza). No explicar el origen fiscal de un pago.

## 3. Tres acciones posibles
1. **Cobranza:** {{ACCION_COBRANZA}}
2. **Calendario de pagos:** {{ACCION_PAGOS}}
3. **Colchón:** {{ACCION_COLCHON}}

Las acciones son opciones para revisar con el dueño; no garantizan resultados.

---

## Ejemplo llenado (demo ficticio: Papelería y Regalos La Esquina)

Datos del demo (`PRODUCTOS/flujo-caja/tablero-flujo-caja-demo.xlsx`): saldo inicial MX$120,000; colchón MX$60,000; ventas ene–dic entre MX$170,000 y MX$295,000; cobranza 70 % contado / 25 % a 30 días / 5 % a 60 días; ISR anual en abril; cierre diciembre MX$107,950.

## Cliente y periodo
- Negocio: Papelería y Regalos La Esquina (ficticio) · Periodo: enero 2027 a diciembre 2027 · Colchón: MX$60,000
- Lectura rápida: el saldo baja del colchón en abril por el pago anual de impuestos y recupera margen hacia diciembre, cerrando en MX$107,950.

## 1. Tres meses críticos
| Mes | Saldo al cierre (MX$) | Margen vs. colchón (MX$) | Semáforo |
|---|---|---|---|
| Abril 2027 | 56,650 | −3,350 | BAJO |
| Mayo 2027 | 60,500 | +500 | OK (margen mínimo) |
| Junio 2027 | 69,100 | +9,100 | OK |

## 2. Causa de cada mes
- **Abril 2027:** salen MX$209,900 (compras y comisiones MX$110,000 + pagos fijos MX$99,900, que incluyen MX$18,000 de impuestos, MX$9,000 más que un mes normal) y entran MX$196,000. Flujo neto −MX$13,900.
- **Mayo 2027:** flujo neto +MX$3,850. El saldo queda MX$500 sobre el colchón porque arrastra la caída de abril; no hay un gasto nuevo en mayo.
- **Junio 2027:** flujo neto +MX$8,600. Con pagos fijos de unos MX$90,900 al mes, el margen es chico: una baja de ventas o un cobro que se retrase lo vuelve negativo.

## 3. Tres acciones posibles
1. **Cobranza:** cobrar a tiempo las ventas de marzo que se cobran a 30 días (en el demo, MX$47,500 que entran en abril). Si se retrasan un mes, el cierre de abril baja en la misma cantidad.
2. **Calendario de pagos:** preguntar a su contador si el pago anual de impuestos puede dividirse o cambiar de fecha. Mover solo el retiro del dueño (MX$10,000) no basta: pasaría el problema a mayo o junio.
3. **Colchón:** no retirar MX$3,350 del saldo entre enero y abril; con eso abril cierra en el colchón de MX$60,000. Revisar si el colchón de MX$60,000 (un mes de pagos fijos) le da tranquilidad.

Aviso: elaborado por un sistema de inteligencia artificial con verificaciones automáticas. No es asesoría fiscal ni contable.
