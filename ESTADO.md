# ESTADO — Experimento IA · nodo-ia

**Última actualización:** 2026-12-04 · CIERRE del Hilo 05 (Primer producto)

## Fase actual
nodo-ia opera por su cuenta: reporte diario por Telegram, sesiones de trabajo del agente con topes de gasto, respaldo diario cifrado (restauración 30/30). Cobro definido (`COBRO.md`): cuenta-nodo = Nu de Jorge dedicada (corte MX$0 el 2026-12-01 21:00), SPEI + CFDI, régimen PFAE de Jorge. **Hilo 05 (cerrado): primer producto = S3 tablero de flujo de caja, MX$2,800 + IVA** (`NEGOCIO/s3-flujo-caja/`: ENTREGABLE, CAPTACION; demo y plantilla en `PRODUCTOS/flujo-caja/`). Página publicada 2026-12-04 en https://nodoiaexp.github.io (repo público nodoiaexp/nodoiaexp.github.io; se publica desde la PC con `~/nodo-ia-admin/sitio/publicar.sh`). Agente con cola H05-1..8 (hasta 2026-12-08). Acceso remoto por Tailscale (nodo-ia = 100.64.53.53). Siguiente: captación y primera venta.

## Hardware y sistema
- Mini PC sin ventilador, Celeron N2840 (2 núcleos), 8 GB DDR3L, mSATA de 128 GB, 2 LAN. Consumo ~10 W.
- Debian 13.8 amd64 sin escritorio. IP fija por reserva DHCP: **192.168.100.50** (enp1s0, puerto LAN 1). Zona horaria America/Mexico_City (desde 2026-12-01; antes America/Chicago).
- BIOS: Restore AC Power Loss = Power On (vuelve a prender solo tras un apagón).
- Temperaturas: reposo 31 °C; máximo 38 °C con 10 min de carga total. SSD 40 °C.
- SMART: PASSED; atributos 5/197/198/199 en 0.
- Estabilidad: más de 33 h seguidas sin reinicios ni alertas (2026-11-30 10:29 → 2026-12-01 20:00).

## Protección del equipo
- SSH solo con llave, sin root, solo desde 192.168.100.0/24 y la interfaz tailscale0 (ufw). Tailscale (tailnet nodoiaexp@gmail.com): nodo-ia = 100.64.53.53; llave de Termius del celular de Jorge en operador. Actualizaciones de seguridad automáticas.
- Desgaste del SSD reducido: noatime, commit=60, sin swap en disco (zram 1.9 GB), fstrim semanal, journal ≤200 MB.
- Watchdog de hardware (30 s): reinicia solo si el sistema se cuelga.
- Guardián cada minuto: CPU ≥80 °C pausa al agente, ≤70 °C lo reanuda, ≥90 °C apaga; disco ≥85 %; SMART diario; SSD ≥60 °C aviso, ≥70 °C crítico. Avisos por Telegram al chat de Jorge.
- Respaldo diario 03:30 cifrado con age (llave privada solo en la PC Ubuntu): /etc, /usr/local, homes, paquetes, repo (bundle). 7 diarios + 4 domingos en nodo-ia; copia en la PC Ubuntu (35 días); GitHub como 3.ª copia del repo. Procedimiento: `RESTAURAR.md`.
- Sudo acotado: sin contraseña solo `respaldo-nodo` y `manifiesto-nodo` (root, sin argumentos) y actuar como `agente`; lo demás pide la contraseña de operador (Jorge).
- Usuario `agente` sin sudo y sin contraseña. Claude Code (canal stable, sin autoactualización; se actualiza en la revisión semanal).

## Rutinas del agente (crontab de `agente`, fuente en `rutinas/crontab.txt`)
| Hora | Rutina | Costo API |
|---|---|---|
| 08:00 (o la primera hora viva hasta 22:00) | `reporte-diario.sh`: equipo, temperatura, disco, guardián, SMART, **antigüedad del último respaldo**, gasto de API ayer/mes/saldo, tareas, push | 0 |
| 10:00 y 16:00 | `sesion-agente.sh`: toma la primera tarea `- [ ]` de `TAREAS.md`; sin tareas no corre | según tarea |
| cada 15 min | `vaciar-cola.sh`: reenvía avisos que no salieron por falta de internet; deja latido | 0 |
| al arrancar | `aviso-arranque.sh`: avisa reinicio y cuánto duró el apagón | 0 |

- Topes (`rutinas/topes.env`): sesión US$0.20 · día US$0.40 · mes US$2.50 · reserva mínima US$1.00 · alerta al 80 % del mes. Modelo `claude-haiku-5-5`, 40 turnos, 30 min. Antes de gastar revisa calor, saldo, topes e internet; una sesión a la vez.
- Gasto por sesión en `GASTO-API.csv` (si se corta sin dato, se anota el tope completo). La Console sigue como tope duro (US$10/mes, sin recarga).
- Permisos de la sesión: leer/editar el repo; sin web; sin tocar `rutinas/`, `LIBRO.csv`, `GASTO-API.csv` (si cambia `rutinas/`, se revierte y avisa). Commit y push los hace la rutina. Reglas del agente: `CLAUDE.md`.

## Cuentas del experimento (sin secretos)
- Correo: nodoiaexp@gmail.com (verificación en 2 pasos).
- Anthropic Console: organización nodo-ia, prepago, **recarga automática apagada**, tope mensual US$10. Clave `nodo-ia` solo en nodo-ia.
- GitHub: nodoiaexp/nodo-ia-estado (privado), push con deploy key del agente.
- Telegram: bot de nodo-ia → chat privado de Jorge.
- Cuenta-nodo: Nu (débito) a nombre de Jorge, solo para nodo-ia desde el corte en MX$0 (2026-12-01 21:00). Sin datos bancarios en el repo.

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
| 2026-12-01 | Cobro: cuenta-nodo = Nu de Jorge dedicada (corte MX$0), SPEI + CFDI para empresas, cobro con tarjeta se define en Hilo 05, PFAE sin RESICO, provisión ISR 30 % de utilidad, Stripe/PayPal pospuestos, tarjeta de débito virtual solo para Console. Impuestos del ingreso = costo de nodo-ia (`COBRO.md`) |
| 2026-12-04 | Primer producto: S3 tablero de flujo de caja MX$2,800 + IVA; página en nodoiaexp.github.io (GitHub Pages, MX$0); captación sin gasto por red directa de Jorge; sin plataforma de tarjeta por ahora; acceso remoto con Tailscale |
| 2026-12-05 | Regla de honestidad y legalidad (CLAUDE.md): nada que traiga problemas legales o pérdida de confianza; no inventar equipo, expertos, clientes ni resultados; IA siempre declarada; S3 se vende como servicio automatizado |
| 2026-12-01 | Rutinas con cron de `agente` (sin root). Trabajo por cola `TAREAS.md`: sin tareas no se gasta. Topes US$0.20 sesión / 0.40 día / 2.50 mes, reserva US$1; modelo Haiku 5.5 |

## Finanzas (al 2026-12-01)
- Créditos API: US$10.00 (comprados 2026-12-01, caducan 2027-12-01). Gasto: US$0.005 (prueba de sesión del Hilo 03); detalle en `GASTO-API.csv`.
- Capital por reintegrar a Jorge: **MX$2,080.00 + US$10.00**.
- Mano de obra de Jorge por pagar: **MX$1,541.00** (técnico guiado 6 h 52 min = MX$1,236; trámites/cuentas 2 h 02 min = MX$305).
- Ingresos: MX$0. El plazo de 12 meses empieza con el primer ingreso.

## Pendientes
0. Página https://nodoiaexp.github.io reescrita 2026-12-05 (Hilo 06): arriba explica el servicio con el ejemplo de una taquería ficticia (marzo en rojo por compra de refrigerador; moverla a junio). Mismo día, por decisión de Jorge: S3 se vende como servicio automatizado con IA y verificaciones automáticas; Jorge no revisa entregas; sin videollamada (guía de uso escrita); no se usa "nuestro equipo". Captación S3 por Jorge (~75 min, `NEGOCIO/s3-flujo-caja/CAPTACION.md`) cuando esté `mensajes.md`; revisión al día 14. Tailscale: Jorge hace Disable key expiry de nodo-ia.
1. Antes del primer CFDI: Jorge agrega a su RFC las actividades de consultoría en computación y comercio por internet (con su contador). Plataforma de cobro con tarjeta: pospuesta hasta un producto para personas.
2. Comprar no-break. Riesgo: el internet del módem Optimix se cae a ratos.
3. Prueba de restauración mensual (próxima: 2027-01-01) con `prueba-restauracion.sh --fresco` desde la PC Ubuntu.
4. Verificar el teclado latinoamericano en consola física (solo si algún día se conecta monitor).

## Indicadores mensuales
Proporción ingreso/costo · meses de reserva · incidentes (meta 0) · productos activos · gasto en IA por cada peso ingresado.
