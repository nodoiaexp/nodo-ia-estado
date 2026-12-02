# COBRO — cómo recibe ingresos nodo-ia (Hilo 04, 2026-12-01)

Sin secretos ni datos bancarios: la CLABE, números de tarjeta y accesos **nunca** van al repo.
Jorge agrega la CLABE a mano al enviar una cotización.

## Esquema
| Pieza | Decisión | Costo |
|---|---|---|
| Titular | Jorge, persona física, con su RFC (todo ingreso es legalmente suyo) | — |
| Cuenta de cobro | **Cuenta Nu (débito) de Jorge, dedicada solo a nodo-ia desde que queda en saldo 0** ("cuenta-nodo"). Jorge ya tiene Mercado Pago (en uso) y Klar (crédito); la Nu casi no la usaba. Movimientos anteriores al corte no son de nodo-ia | 0 apertura, 0 mensualidad |
| Cobro a empresas (servicios) | **Transferencia SPEI** a la CLABE de cuenta-nodo + CFDI desde el portal gratuito del SAT. Anticipo 50 % / 50 % contra entrega | 0 % |
| Cobro con tarjeta (personas, productos) | Plataforma por definir en el Hilo 05 (Mercado Pago queda descartado: es la cuenta personal de Jorge); debe depositar a cuenta-nodo | ~3.49 % + MX$4 + IVA (al instante); 2.95 % + MX$4 a 30 días; más retenciones de plataforma (2.5 % ISR + 8 % IVA con RFC; ~20 % sin RFC) |
| Stripe / PayPal | **Pospuestos**: se abren solo con el primer cliente extranjero o producto en USD | — |
| Tarjeta separada | Tarjeta de **débito** virtual de cuenta-nodo. Únicos usos: recargas de la Anthropic Console y herramientas aprobadas. Nunca crédito | 0 |

## Flujo del dinero
1. Ingreso entra a cuenta-nodo (SPEI o link). Nada de efectivo ni cuentas personales de Jorge.
2. Jorge manda el aviso/comprobante (sin datos sensibles) al hilo de revisión semanal; ese hilo registra en `LIBRO.csv`: `ingreso` (bruto), `comision_cobro`, `retencion_isr`, `retencion_iva`, `impuesto`.
3. Orden de pago (DECISIONES 2026-11-29): 1) costos del mes (API, comisiones, **impuestos atribuibles al ingreso**), 2) mano de obra de Jorge, 3) sobrante 60 % reintegro de capital / 40 % reserva.
4. Pagos a Jorge = transferencia de cuenta-nodo a su cuenta personal, registrada en LIBRO con comprobante.
5. Recarga de la Console: manual, con la tarjeta de cuenta-nodo, solo con saldo existente (recarga automática sigue apagada).
6. La reserva se queda en cuenta-nodo (apartado/cajita).

## Facturación e impuestos
- Precios a empresas: **MX$ + IVA** salvo que el régimen de Jorge diga otra cosa.
- El RFC de Jorge debe tener una actividad que cubra servicios de consultoría/desarrollo de software y venta de contenidos digitales. Si no la tiene, se actualiza antes del primer cobro.
- Cada CFDI y cotización lleva: "Elaborado con asistencia de inteligencia artificial, revisado por el titular".
- Impuestos causados por ingresos de nodo-ia son costo de nodo-ia, no de Jorge.

## Fuentes (verificadas 2026-12-01)
- Comisiones link de pago: https://www.mercadopago.com.mx/herramientas-para-vender/link-de-pago
- Retenciones 2026 en plataformas: https://www.mercadopago.com.mx/blog/cambios-fiscales-mexico
- Alta Stripe MX: https://support.stripe.com/questions/required-information-to-open-your-stripe-account-in-mexico
Confirmar la tarifa exacta en la sección Comisiones de la cuenta antes del primer cobro.
