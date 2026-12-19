# Validar respuestas del cuestionario · Tablero S3

Uso: Jorge revisa cada cuestionario contestado **antes** de armar el tablero. Es revisión de consistencia, no asesoría fiscal, contable ni jurídica. Resultado: "listo para tablero" o "pendiente de aclarar". Coherente con `cuestionario.md` (qué se pide) y `legal/aviso-privacidad.md` §2 y §6 (qué se recaba y cuándo se elimina).

## Chequeo
- [ ] **P1 saldo:** un número en pesos, no rango. Si dice "entre X y Y", aclarar (mensaje 1).
- [ ] **P2 ventas:** al menos 6 meses, cada uno con nombre de mes y monto. Si es estimación, anotarlo.
- [ ] **P3 temporada y P4 crecimiento:** P4 vacía o "no sé" → 0 %, anotado como supuesto.
- [ ] **P5 cobranza:** contado + 30 días + 60 días = **100 %**. Si no suma 100, no corregir a ojo: aclarar (mensaje 2).
- [ ] **P6 cuentas por cobrar:** monto y mes de cobro. Mes fuera del periodo del tablero → anotar.
- [ ] **P7 clientes lentos:** % de ventas entre 0 y 100; si es > 0, pedir el mes de cobro.
- [ ] **P8 y P9 costos:** mercancía + comisiones por cada $100 no pueden pasar de 100; si pasan, aclarar.
- [ ] **P10 pagos fijos:** los 8 rubros con número; 0 si no aplica. Ningún rubro vacío.
- [ ] **P11 y P12 pagos grandes:** cada pago con **monto y mes**. Sin mes, no entra al tablero hasta aclarar.
- [ ] **P13 créditos:** pago mensual y mes de término, o "ninguno".
- [ ] **P14 colchón:** número **> 0**. Si es 0, vacío o "no sé", usar un mes de pagos fijos (P10 + créditos) y anotar que es estimación.
- [ ] **Montos:** punto como decimal ("4.5 mil" = 4,500 solo si dice "mil"). Coma decimal ("4,5") o "85.000" ambiguo → aclarar. Nunca adivinar.

## Datos que no pedimos
Aplica si llegan contraseñas o claves, accesos al SAT, e.firma, estados de cuenta completos, o datos de terceros (nombres o saldos de clientes o empleados, CLABE, números de tarjeta).
1. **No usarlos.** No copiarlos al tablero, a la nota de hallazgos ni a la bitácora.
2. **Pedir que no los envíe** y que no los reenvíe (mensaje 3).
3. **Eliminarlos** del texto, archivo o correo de trabajo. Si ya estaban en el repo, no se suben.
4. **Anotar en la bitácora solo:** fecha, tipo de dato (p. ej. "estado de cuenta") y "borrado: sí". Nunca el dato.
5. **Datos de terceros:** usar solo totales agregados que sirven (p. ej. "me deben $40 mil"), sin nombres.
6. **Contraseñas o claves:** no se usan ni se prueban. Avisar a Jorge de inmediato para que el cliente las cambie.
7. Decir "borrado" solo cuando ya se borró.

## Mensajes para aclarar
Jorge los envía, reemplazando `{{NOMBRE}}`. Cada uno lleva al final el aviso de IA.

**1. Rangos**
> Hola {{NOMBRE}}, gracias por tus respuestas. Para el tablero necesito números exactos, no rangos. ¿Me confirmas tu saldo actual y el monto de {{MES}} en pesos, por ejemplo 85000?
> *Elaborado con asistencia de inteligencia artificial y verificaciones automáticas.*

**2. Cobranza**
> Hola {{NOMBRE}}, en la pregunta 5 los porcentajes suman {{SUMA}} %. ¿Me confirmas cuánto cobras de contado, a 30 días y a 60 días, para que sumen 100 %?
> *Elaborado con asistencia de inteligencia artificial y verificaciones automáticas.*

**3. Datos que no pedimos**
> Hola {{NOMBRE}}, gracias por el envío. Te pido no mandar contraseñas, claves ni estados de cuenta completos: con los totales de las preguntas basta. Eliminé lo que no era necesario y no lo usaremos. Si tienes dudas, escríbeme.
> *Elaborado con asistencia de inteligencia artificial y verificaciones automáticas.*

Enviar el mensaje 3 solo después de borrar el material. No prometer nada más de lo que se hizo.
