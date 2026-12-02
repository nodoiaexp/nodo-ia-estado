#!/bin/bash
# vaciar-cola.sh — reenvía los avisos que quedaron en cola por falta de internet (Hilo 03). Cron: cada 15 min.
# También deja un "latido" (epoch) para que aviso-arranque.sh calcule cuánto duró un apagón.
set -uo pipefail
. "$(dirname "$(readlink -f "$0")")/comun.sh"
date +%s > "$EST/ultimo-latido"                      # latido: sirve para medir apagones
ls "$COLA"/*.txt >/dev/null 2>&1 || exit 0            # cola vacía: no toca la red
vaciar_cola || log "cola: Telegram sigue sin responder"
