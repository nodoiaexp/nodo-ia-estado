# Escenarios de giro · Tablero de flujo de caja (datos ficticios para demos)

> **Aviso:** estos negocios son **ficticios**. Los supuestos los generó una IA (Claude) para usarlos en demos del tablero; no corresponden a clientes, ventas ni resultados reales. No los presente como casos de éxito ni como promesas de ahorro.

## Convenciones

- Moneda: MX$, **sin IVA** (ventas y pagos netos de IVA). Ajustar si el cliente real cobra con IVA.
- Ventas: ingreso mensual esperado por el giro, sin IVA.
- Cobranza: reparto de cada venta entre contado (mismo mes), a 30 días (mes siguiente) y a 60 días (dos meses después). Suma 100 %.
- Compras: costo de mercancía, materia prima o subcontratación como % de ventas.
- Comisiones: terminal, plataformas, pasarelas y vendedores como % de ventas.
- Pagos fijos: montos mensuales por rubro. Los pagos de temporada se indican aparte.
- Colchón: saldo mínimo deseado. Regla práctica de la plantilla: 1 mes de pagos fijos (en el restaurante se usa 0.75 mes, para que la demo muestre una alerta).
- Estos supuestos alimentan la hoja **Supuestos** de `tablero-flujo-caja-plantilla.xlsx`. Los saldos mensuales se ven en la hoja **Flujo** al cargar cada escenario.

## Resumen

| Concepto | Restaurante | Despacho de servicios | Tienda en línea |
|---|---:|---:|---:|
| Saldo inicial (ene) | 85,000 | 140,000 | 60,000 |
| Colchón mínimo | 100,000 | 105,000 | 40,000 |
| Ventas anuales | 2,880,000 | 2,100,000 | 1,935,000 |
| Venta promedio mensual | 240,000 | 175,000 | 161,250 |
| Cobranza (contado / 30 d / 60 d) | 95 / 5 / 0 | 10 / 50 / 40 | 80 / 20 / 0 |
| Compras (% ventas) | 32 % | 18 % | 45 % |
| Comisiones (% ventas) | 2.5 % | 1 % | 5 % |
| Pagos fijos mensuales | 133,500 | 104,500 | 39,700 |
| Pago de temporada | 15,000 (dic) | 30,000 (dic) | — |
| Cobros pendientes al inicio | — | 45,000 (ene) y 45,000 (feb) | — |

## 1. Restaurante (sucursal única, comida corrida y cena)

**Perfil:** cobro casi todo de contado con tarjeta y efectivo. Ventas más altas en nov-dic. Margen delgado: el saldo inicial (85,000) ya queda por debajo del colchón (100,000), lo que sirve para mostrar la alerta.

### Datos generales

| Dato | Valor |
|---|---:|
| Saldo inicial (bancos + caja) | 85,000 |
| Colchón mínimo | 100,000 |
| Cobranza contado / 30 d / 60 d | 95 % / 5 % / 0 % |
| Compras | 32 % de ventas |
| Comisiones (terminal y apps) | 2.5 % de ventas |
| Cobros pendientes al inicio | 0 |

### Ventas por mes

| Mes | Ventas (MX$) |
|---|---:|
| Enero | 215,000 |
| Febrero | 200,000 |
| Marzo | 230,000 |
| Abril | 235,000 |
| Mayo | 240,000 |
| Junio | 225,000 |
| Julio | 245,000 |
| Agosto | 235,000 |
| Septiembre | 225,000 |
| Octubre | 250,000 |
| Noviembre | 270,000 |
| Diciembre | 310,000 |
| **Total** | **2,880,000** |

### Pagos fijos mensuales

| Rubro | Monto (MX$) |
|---|---:|
| Nómina (cocina y piso) | 58,000 |
| Renta del local | 20,000 |
| Servicios (luz, gas, agua, internet) | 15,000 |
| Software y POS | 2,500 |
| Publicidad (redes, volantes) | 3,000 |
| Impuestos mensuales (estimado) | 9,000 |
| Retiros del dueño | 22,000 |
| Mantenimiento y otros fijos | 4,000 |
| **Total mensual** | **133,500** |

Pago de temporada: aguinaldo en diciembre, 15,000.

## 2. Despacho de servicios (diseño y administración para pymes)

**Perfil:** facturas a 30 y 60 días. Ventas irregulares, con picos en sep-nov. Tiene cuentas por cobrar al inicio. Cobra la mayor parte a crédito, así que el saldo depende de la cobranza.

### Datos generales

| Dato | Valor |
|---|---:|
| Saldo inicial (bancos + caja) | 140,000 |
| Colchón mínimo | 105,000 |
| Cobranza contado / 30 d / 60 d | 10 % / 50 % / 40 % |
| Compras (subcontratos, licencias de proyecto) | 18 % de ventas |
| Comisiones (cobro con tarjeta y transferencias) | 1 % de ventas |
| Cobros pendientes al inicio | 45,000 en enero y 45,000 en febrero |

### Ventas por mes

| Mes | Ventas (MX$) |
|---|---:|
| Enero | 150,000 |
| Febrero | 120,000 |
| Marzo | 180,000 |
| Abril | 170,000 |
| Mayo | 160,000 |
| Junio | 190,000 |
| Julio | 175,000 |
| Agosto | 165,000 |
| Septiembre | 200,000 |
| Octubre | 210,000 |
| Noviembre | 230,000 |
| Diciembre | 150,000 |
| **Total** | **2,100,000** |

### Pagos fijos mensuales

| Rubro | Monto (MX$) |
|---|---:|
| Nómina (2 personas) | 46,000 |
| Renta de oficina | 9,000 |
| Servicios (luz, internet, teléfono) | 3,500 |
| Software y suscripciones | 4,000 |
| Publicidad | 2,000 |
| Impuestos mensuales (estimado) | 12,000 |
| Retiros del dueño | 25,000 |
| Otros fijos | 3,000 |
| **Total mensual** | **104,500** |

Pago de temporada: aguinaldo en diciembre, 30,000.

## 3. Tienda en línea (ropa y accesorios, venta propia y en marketplace)

**Perfil:** la mayoría paga con tarjeta o a través de la plataforma. Costo de mercancía alto. Pico de noviembre (temporada de descuentos) y diciembre. Las comisiones de pasarela y marketplace pesan más que en los otros dos.

### Datos generales

| Dato | Valor |
|---|---:|
| Saldo inicial (bancos + caja) | 60,000 |
| Colchón mínimo | 40,000 |
| Cobranza contado / 30 d / 60 d | 80 % / 20 % / 0 % |
| Compras (mercancía) | 45 % de ventas |
| Comisiones (pasarela, marketplace) | 5 % de ventas |
| Cobros pendientes al inicio | 0 |

### Ventas por mes

| Mes | Ventas (MX$) |
|---|---:|
| Enero | 120,000 |
| Febrero | 110,000 |
| Marzo | 130,000 |
| Abril | 125,000 |
| Mayo | 135,000 |
| Junio | 140,000 |
| Julio | 130,000 |
| Agosto | 145,000 |
| Septiembre | 150,000 |
| Octubre | 170,000 |
| Noviembre | 300,000 |
| Diciembre | 280,000 |
| **Total** | **1,935,000** |

### Pagos fijos mensuales

| Rubro | Monto (MX$) |
|---|---:|
| Nómina y honorarios (1 persona + apoyo parcial) | 14,000 |
| Renta de bodega | 5,000 |
| Servicios e internet | 1,500 |
| Suscripción de la plataforma de tienda | 1,200 |
| Publicidad fija (agencia o mensualidad) | 4,000 |
| Impuestos mensuales (estimado) | 4,000 |
| Retiros del dueño | 8,000 |
| Otros fijos (empaque, papelería) | 2,000 |
| **Total mensual** | **39,700** |

La publicidad variable (campañas por ventas) no está en esta tabla. Si se quiere modelar, conviene agregarla como % de ventas en un escenario aparte.

Pago de temporada: ninguno en el escenario base.

## Notas de uso en demos

- **Restaurante:** el saldo inicial está bajo el colchón. Sirve para mostrar la alerta "BAJO el colchón".
- **Despacho:** el saldo inicial es alto, pero la cobranza a 60 días y el aguinaldo de diciembre pesan. Sirve para mostrar el efecto de los cobros pendientes.
- **Tienda:** el margen mensual promedio es positivo. Noviembre pesa por el costo de mercancía que se paga antes de cobrar.
- Los saldos mensuales no se simularon: la verificación con script fue denegada en esta sesión. Antes de usar estos números en una demo, cargar cada escenario en la plantilla y revisar la hoja **Flujo**.
- Los números son orientativos. Al usarlos en una demo, indicar que son ficticios y que los genera una IA.
