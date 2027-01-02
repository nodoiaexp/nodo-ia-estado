#!/bin/bash
# reporte-diario.sh — reporte diario de nodo-ia por Telegram y en el repo (Hilo 03; repo desde Hilo 05). Costo de API: cero.
# Además de Telegram, agrega el reporte a REPORTES/AAAA-MM.md y lo sube a GitHub (lo leen los hilos y el coordinador).
# Cron lo llama cada hora de 08 a 22 con --si-falta: solo envía si hoy aún no salió (cubre apagones).
# Sin argumentos lo envía siempre (prueba manual).
set -uo pipefail                                      # sin -e: un dato que falle no debe tumbar el reporte
. "$(dirname "$(readlink -f "$0")")/comun.sh"         # rutas, topes y funciones

HOY=$(date +%F)                                       # fecha local de hoy
MARCA="$EST/reporte-$HOY"                             # existe si el reporte de hoy ya salió (o quedó encolado)
if [ "${1:-}" = "--si-falta" ] && [ -e "$MARCA" ]; then exit 0; fi

AHORA=$(date +%s); AVISOS=()                          # AVISOS junta lo que requiere atención

# --- Equipo ---
UP=$(hace "$(cut -d. -f1 /proc/uptime)")              # tiempo encendido
T=$(cat /sys/class/hwmon/hwmon*/temp*_input 2>/dev/null | sort -n | tail -1); T=$(( ${T:-0} / 1000 ))   # °C máx.
DISCO=$(df --output=pcent / | tail -1 | tr -dc 0-9)   # % de uso del disco
RAM=$(awk '/MemAvailable/ {printf "%.1f", $2/1048576}' /proc/meminfo)   # GB disponibles
GUARD=$(cat /var/lib/guardian/estado 2>/dev/null || echo desconocido)   # normal / pausado
[ "$GUARD" = normal ] || AVISOS+=("guardián: $GUARD")
[ "$DISCO" -lt 85 ] || AVISOS+=("disco al $DISCO %")
SMART=$(cat /var/lib/guardian/smart_ultimo 2>/dev/null || echo 0)       # epoch del último SMART
SMART_TXT="hace $(hace $((AHORA - SMART)))"; [ $((AHORA - SMART)) -lt 129600 ] || AVISOS+=("SMART sin revisar desde $SMART_TXT")

# --- Respaldo: sello que deja respaldo-nodo; si no existe, lo que sabe systemd ---
if { read -r R_EPOCH R_NOMBRE R_TAM < "$SELLO_RESPALDO"; } 2>/dev/null; then
    R_EDAD=$((AHORA - R_EPOCH))
    RESP="hace $(hace "$R_EDAD") ($R_TAM)"
else
    R_TS=$(systemctl show respaldo.service -p ExecMainExitTimestamp --value 2>/dev/null)
    if [ -n "$R_TS" ]; then R_EDAD=$((AHORA - $(date -d "$R_TS" +%s))); RESP="hace $(hace "$R_EDAD") (según systemd, $(systemctl show respaldo.service -p Result --value))"
    else R_EDAD=999999; RESP="sin dato"; fi
fi
if [ "$R_EDAD" -gt $((RESPALDO_MAX_H * 3600)) ]; then RESP="❌ $RESP"; AVISOS+=("respaldo con más de $RESPALDO_MAX_H h"); else RESP="✅ $RESP"; fi
[ "$(systemctl show respaldo.service -p Result --value 2>/dev/null)" = success ] || AVISOS+=("respaldo.service no terminó en success")

# --- Gasto de API (libro local GASTO-API.csv; la Console es la fuente oficial) ---
AYER=$(date -d yesterday +%F); MES=$(date +%Y-%m-01)
G_AYER=$(gasto_entre "$AYER" "$AYER"); N_AYER=$(sesiones_en "$AYER")
G_MES=$(gasto_desde "$MES"); G_TOT=$(gasto_desde 0000-00-00)
SALDO=$(awk -v a="$SALDO_INICIAL_USD" -v b="$G_TOT" 'BEGIN {printf "%.2f", a-b}')
PCT=$(awk -v g="$G_MES" -v t="$TOPE_MES_USD" 'BEGIN {printf "%d", 100*g/t}')
[ "$PCT" -lt "$ALERTA_PCT" ] || AVISOS+=("gasto del mes al $PCT % del tope")
awk -v s="$SALDO" -v r="$RESERVA_MIN_USD" 'BEGIN {exit !(s<r)}' && AVISOS+=("saldo estimado bajo la reserva: sesiones detenidas")

# --- Agente y repo ---
PEND=$(pendientes | wc -l)                            # tareas sin hacer
PJ=$(awk '/^## /{sec=$0} sec=="## Para Jorge" && /^- \[ \]/' "$TAREAS" 2>/dev/null | wc -l)   # peticiones a Jorge
[ "$PJ" = 0 ] || AVISOS+=("$PJ peticiones para Jorge en TAREAS.md")
PC=$(awk '/^## /{sec=$0} sec=="## Para coordinador" && /^- \[ \]/' "$TAREAS" 2>/dev/null | wc -l)   # notas para el coordinador
ADELANTE=$(git -C "$REPO" rev-list --count '@{u}..HEAD' 2>/dev/null || echo "?")   # commits sin subir
[ "$ADELANTE" = 0 ] || AVISOS+=("repo con $ADELANTE commits sin subir a GitHub")
SES_AYER=$(awk -F, -v d="$AYER" 'NR>1 && $1==d && $3!~/^previo/ {printf "\n  · %s %s (US$%.4f, %s)", $2, substr($3,1,70), $6, $7}' "$GASTO")   # una línea por sesión de ayer
ULT=$(git -C "$REPO" log -1 --date=format:'%d/%m %H:%M' --format='%cd: %s' 2>/dev/null | cut -c1-70)
EN_COLA=$(ls -1 "$COLA"/*.txt 2>/dev/null | wc -l)    # avisos que no han salido

# --- Mensaje ---
MSG="[nodo-ia] Reporte $HOY $(date +%H:%M)
Equipo: encendido $UP · CPU $T °C · disco $DISCO % · RAM libre $RAM GB · guardián $GUARD · SMART $SMART_TXT
Respaldo: $RESP
API: ayer US\$$G_AYER ($N_AYER sesiones) · mes US\$$G_MES de $TOPE_MES_USD ($PCT %) · saldo est. US\$$SALDO
Agente: $PEND tareas pendientes · $PC notas para coordinador · último commit $ULT
Sesiones de ayer:${SES_AYER:- ninguna}"
[ "$EN_COLA" = 0 ] || MSG="$MSG
($EN_COLA avisos atrasados en cola; salen enseguida)"
if [ "${#AVISOS[@]}" -eq 0 ]; then MSG="$MSG
Sin alertas."; else MSG="$MSG
⚠️ Atención: $(IFS=';'; echo "${AVISOS[*]}" | sed 's/;/; /g')"; fi

vaciar_cola || true                                   # primero lo atrasado, en orden
avisar "$MSG"                                         # envía o encola
touch "$MARCA"                                        # hoy ya no se repite

# --- Copia en el repo: REPORTES/AAAA-MM.md (un archivo por mes, el más nuevo abajo) ---
(
    flock -w 120 9 || { log "repo ocupado: reporte no escrito en el repo"; exit 0; }   # no chocar con una sesión
    mkdir -p "$REPO/REPORTES"; RF="$REPO/REPORTES/$(date +%Y-%m).md"
    [ -s "$RF" ] || printf '# Reportes diarios de nodo-ia · %s\n\nLos escribe `rutinas/reporte-diario.sh` (costo de API cero). Mismo texto que el Telegram.\n' "$(date +%Y-%m)" > "$RF"
    printf '\n## %s\n```\n%s\n```\n' "$HOY" "$MSG" >> "$RF"
    cd "$REPO" && git add REPORTES && git commit -qm "Reporte diario $HOY" -- REPORTES \
        && subir_repo 2>>"$LOG"   # sin red: sube con la próxima
) 9> "$EST/sesion.lock"
find "$EST" -maxdepth 1 -name 'reporte-*' -mtime +7 -delete   # limpia marcas viejas
log "reporte $HOY: ${#AVISOS[@]} alertas"
"$RUT/apify.sh" || log "apify.sh terminó con error"     # herramienta publicada: avisa solo si hay algo que saber
