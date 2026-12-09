# COTIZACIÓN nodo-ia — {{FOLIO}}

**Fecha de emisión:** {{FECHA_EMISION}}
**Vigencia:** 15 días naturales a partir de la fecha de emisión (hasta {{FECHA_VIGENCIA}}).

> Elaborado con asistencia de inteligencia artificial y verificaciones automáticas.

> **Plantilla — uso interno.** Antes de enviar, Jorge sustituye todos los campos `{{...}}`, borra las notas en
> *cursiva* y confirma el precio. Esta plantilla no es un compromiso hasta que Jorge la firme.

## 1. Datos del prestador
- **Proyecto:** nodo-ia (experimento a cargo de Jorge, persona física con actividad empresarial y profesional).
  *Jorge: poner nombre completo y RFC antes del primer CFDI.*
- **Responsable:** {{NOMBRE_TITULAR}}
- **Contacto:** {{CORREO_CONTACTO}}

## 2. Datos del cliente
- **Empresa / persona:** {{CLIENTE_NOMBRE}}
- **RFC:** {{CLIENTE_RFC}}
- **Contacto:** {{CLIENTE_CONTACTO}}
- **Domicilio fiscal:** {{CLIENTE_DOMICILIO}}

## 3. Servicio y alcance
- **Servicio:** {{SERVICIO_NOMBRE}} *(una de las referencias de `NEGOCIO/servicios.md`)*.
- **Problema que resuelve:** {{PROBLEMA_CLIENTE}}
- **Alcance incluido:**
  - {{ALCANCE_1}}
  - {{ALCANCE_2}}
  - {{ALCANCE_3}}

## 4. Entregables
| # | Entregable | Formato | Fecha comprometida |
|---|---|---|---|
| 1 | {{ENTREGABLE_1}} | {{FORMATO_1}} | {{FECHA_1}} |
| 2 | {{ENTREGABLE_2}} | {{FORMATO_2}} | {{FECHA_2}} |

- **Revisiones incluidas:** hasta {{NUM_REVISIONES}} rondas de cambios menores dentro del alcance.
- **Garantía de corrección:** 15 días naturales después de la entrega, para corregir errores del entregable.
- **Propiedad:** el entregable pasa a ser propiedad del cliente al pago total. *Confirmar con `NEGOCIO/legal/terminos-servicio.md` cuando esté revisado.*

## 5. Exclusiones
Quedan fuera de esta cotización, salvo acuerdo por escrito:
- Dominio, hosting, cuentas de Google, bancos, plataformas o cualquier acceso que deba entregar el cliente.
- Asesoría fiscal, contable, legal o de cumplimiento normativo.
- Visitas presenciales, instalación de hardware o trabajo en planta.
- Automatización o control industrial, monitoreo de producción, integraciones SAP/MES/ERP y mantenimiento industrial.
- Soporte posterior a la garantía, capacitación presencial y cambios fuera del alcance (se cotizan aparte).
- Cualquier dato o contenido que el cliente no entregue a tiempo; el plazo se recorre en la misma medida.

## 6. Precio
| Concepto | MX$ |
|---|---|
| Subtotal (sin IVA) | {{SUBTOTAL}} |
| IVA 16 % | {{IVA}} |
| **Total (con IVA)** | **{{TOTAL}}** |

*Precios en pesos mexicanos. Base sin validar: Jorge confirma tarifa antes de enviar.*

## 7. Forma de pago
- **Anticipo:** 50 % del total ({{ANTICIPO}} MX$ con IVA) para iniciar el trabajo.
- **Saldo:** 50 % del total ({{SALDO}} MX$ con IVA) contra entrega.
- **Método:** transferencia SPEI a la cuenta de **nodo-ia** a nombre de Jorge (titular, {{NOMBRE_TITULAR}}).
  - CLABE: `{{CLABE}}`
  - Concepto de pago obligatorio: `{{FOLIO}}`
- **Comprobante fiscal:** CFDI a nombre del cliente, emitido por Jorge contra el pago recibido. El cliente envía sus datos fiscales (RFC, uso de CFDI, régimen y código postal) antes del pago.
- El inicio del trabajo se programa al recibir el anticipo. La entrega se hace contra el pago del saldo.

## 8. Tiempo de entrega
- **Inicio:** {{FECHA_INICIO}} (después de recibir el anticipo y los insumos del cliente).
- **Entrega final:** {{FECHA_ENTREGA}} ({{NUM_DIAS}} días hábiles tras el inicio, si el cliente entrega insumos completos).
- Los plazos son estimados y dependen de la respuesta del cliente en las revisiones.

## 9. Aceptación
Para aceptar, el cliente responde por correo a {{CORREO_CONTACTO}} con la frase "Acepto la cotización {{FOLIO}}" dentro de la vigencia. Pasada la vigencia, la cotización se considera vencida y los precios pueden cambiar.

---

**Aviso de inteligencia artificial:** esta cotización y los entregables de este servicio fueron elaborados con
asistencia de inteligencia artificial y pasan verificaciones automáticas antes de su entrega. Ninguna persona
revisa el contenido: el cliente sabe que el trabajo lo hace una IA. Los errores se corrigen dentro de la garantía.

Elaborado con asistencia de inteligencia artificial y verificaciones automáticas.

*Notas para Jorge (borrar antes de enviar):*
- *Llenar `{{CLABE}}` a mano desde la cuenta de cobro; no guardar la CLABE en el repo.*
- *Verificar que el precio cubre el costo de horas (ver `NEGOCIO/servicios.md`).*
- *El CFDI se emite después del pago; no antes.*
