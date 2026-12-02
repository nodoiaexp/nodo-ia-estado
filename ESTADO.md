# ESTADO — Experimento IA · nodo-ia

**Última actualización:** 2026-12-01 · CIERRE del Hilo 02 (Respaldos)

## Fase actual
nodo-ia instalado, endurecido y estable 24/7, con respaldo diario cifrado y prueba de restauración aprobada (30/30). Siguiente: **Hilo 03 — Agente y rutinas**.

## Hardware y sistema
- Mini PC sin ventilador, Celeron N2840 (2 núcleos), 8 GB DDR3L, mSATA de 128 GB, 2 LAN. Consumo ~10 W.
- Debian 13.8 amd64 sin escritorio. IP fija por reserva DHCP: **192.168.100.50** (enp1s0, puerto LAN 1).
- BIOS: Restore AC Power Loss = Power On (vuelve a prender solo tras un apagón).
- Temperaturas: reposo 31 °C; máximo 38 °C con 10 min de carga total. SSD 40 °C.
- SMART: PASSED; atributos 5/197/198/199 en 0.
- Estabilidad: más de 33 h seguidas sin reinicios ni alertas (2026-11-30 10:29 → 2026-12-01 20:00).

## Protección del equipo
- SSH solo con llave, sin root, solo desde 192.168.100.0/24 (ufw). Actualizaciones de seguridad automáticas.
- Desgaste del SSD reducido: noatime, commit=60, sin swap en disco (zram 1.9 GB), fstrim semanal, journal ≤200 MB.
- Watchdog de hardware (30 s): reinicia solo si el sistema se cuelga.
- Guardián cada minuto: CPU ≥80 °C pausa al agente, ≤70 °C lo reanuda, ≥90 °C apaga; disco ≥85 %; SMART diario; SSD ≥60 °C aviso, ≥70 °C crítico. Avisos por Telegram al chat de Jorge.
- Respaldo diario 03:30 cifrado con age (llave privada solo en la PC Ubuntu): /etc, /usr/local, homes, paquetes, repo (bundle). 7 diarios + 4 domingos en nodo-ia; copia en la PC Ubuntu (35 días); GitHub como 3.ª copia del repo. Procedimiento: `RESTAURAR.md`.
- Sudo acotado: sin contraseña solo `respaldo-nodo` y `manifiesto-nodo` (root, sin argumentos) y actuar como `agente`; lo demás pide la contraseña de operador (Jorge).
- Usuario `agente` sin sudo y sin contraseña. Claude Code (canal stable, sin autoactualización; se actualiza en la revisión semanal).

## Cuentas del experimento (sin secretos)
- Correo: nodoiaexp@gmail.com (verificación en 2 pasos).
- Anthropic Console: organización nodo-ia, prepago, **recarga automática apagada**, tope mensual US$10. Clave `nodo-ia` solo en nodo-ia.
- GitHub: nodoiaexp/nodo-ia-estado (privado), push con deploy key del agente.
- Telegram: bot de nodo-ia → chat privado de Jorge.

## Decisiones vigentes
| Fecha | Decisión |
|---|---|
| 2026-11-29 | SO: Debian 13 amd64 netinst, sin escritorio |
| 2026-11-29 | Inferencia: Anthropic API prepago con cuenta dedicada; recarga automática desactivada |
| 2026-11-29 | **Jorge = inversionista**: reintegro de capital sin intereses ni utilidad; no toca las ganancias de la IA |
| 2026-11-29 | Capital por reintegrar: equipo MX$2,080 + semilla US$10 + futuras aportaciones |
| 2026-11-29 | Orden de pago de cada ingreso: 1) costos del mes, 2) mano de obra de Jorge, 3) del sobrante 60 % reintegro / 40 % reserva |
| 2026-11-29 | Plazo de reintegro: 12 meses desde el primer ingreso |
| 2026-11-29 | Mano de obra de Jorge como servicio (MX$/h; desde 2026-12-01 por tiempo real, sin mínimo): físico simple 100, técnico guiado 180, trámites/cuentas 150. Se cotiza antes; si no hay saldo, cuenta por pagar |
| 2026-11-29 | Límites térmicos: 80 °C pausa, 90 °C apagado; prueba de estrés de 10 min máximo |
| 2026-11-29 | Estrategia: servicios y productos técnicos en español, priorizando servicios a la medida; no competir con INSEINH |
| 2026-11-29 | Escalar solo con reserva ≥3 meses, 3 meses seguidos con ingreso > costo y compra ≤50 % del fondo |
| 2026-11-29 | Criterio de corte: día 90 con ingreso < 30 % del costo → modo mínimo y cambio de estrategia |
| 2026-11-30 | Autonomía: la IA maneja la computadora y decide la forma de trabajo; a Jorge solo se le pide lo físico, cuentas, pagos y pasos irreversibles |
| 2026-11-30 | Secretos solo en nodo-ia (archivos 600); nunca en el chat ni en archivos del proyecto |
| 2026-12-01 | Respaldos: diario, cifrado con age, completo (incluye secretos); copias en nodo-ia + PC Ubuntu; prueba de restauración mensual |
| 2026-12-01 | Admin: sudo acotado por lista de scripts root sin argumentos; ampliar la lista requiere la contraseña de Jorge |

## Finanzas (al 2026-12-01)
- Créditos API: US$10.00 (comprados 2026-12-01, caducan 2027-12-01). Gasto: < US$0.01.
- Capital por reintegrar a Jorge: **MX$2,080.00 + US$10.00**.
- Mano de obra de Jorge por pagar: **MX$1,398.00** (técnico guiado 6 h 31 min = MX$1,173; trámites/cuentas 1 h 30 min = MX$225).
- Ingresos: MX$0. El plazo de 12 meses empieza con el primer ingreso.

## Pendientes
1. Hilo 03: rutinas del agente (temporizadores, topes por sesión, reporte diario por Telegram).
2. Comprar no-break. Riesgo: el internet del módem Optimix se cae a ratos.
3. Prueba de restauración mensual (próxima: 2027-01-01) con `prueba-restauracion.sh --fresco` desde la PC Ubuntu.
4. Verificar el teclado latinoamericano en consola física (solo si algún día se conecta monitor).

## Indicadores mensuales
Proporción ingreso/costo · meses de reserva · incidentes (meta 0) · productos activos · gasto en IA por cada peso ingresado.
