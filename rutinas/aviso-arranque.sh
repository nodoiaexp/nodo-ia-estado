#!/bin/bash
# aviso-arranque.sh — avisa que nodo-ia arrancó (casi siempre = hubo apagón; no hay no-break) (Hilo 03).
# Cron @reboot. Espera a que haya red; si no llega, el aviso queda en cola.
set -uo pipefail
. "$(dirname "$(readlink -f "$0")")/comun.sh"
sleep 90                                              # deja que el módem y la red levanten
ANT=$(cat "$EST/ultimo-latido" 2>/dev/null || echo 0) # último minuto en que el nodo estaba vivo
if [ "$ANT" -gt 0 ]; then CAIDO="apagado ~$(hace $(( $(date +%s) - ANT ))) (desde $(date -d @"$ANT" '+%F %H:%M'))"; else CAIDO="sin dato de cuánto estuvo apagado"; fi
avisar "[nodo-ia] Arranqué a las $(date -d "$(uptime -s)" +%H:%M) del $(date +%F); $CAIDO. Posible apagón."
log "arranque: $CAIDO"
