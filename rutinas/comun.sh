# comun.sh — definiciones compartidas de las rutinas del agente (Hilo 03).
# Vive en ~/nodo/rutinas/ (repo del agente). Lo cargan los scripts de rutinas; no se ejecuta solo.
# Nunca imprime secretos: el token de Telegram y la API key se cargan del .env sin mostrarlos.

PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"   # PATH fijo (cron trae uno mínimo)
export PATH                                           # lo heredan claude, git y curl
export TZ=America/Mexico_City                         # hora de Jorge (CDMX, sin horario de verano)

REPO="$HOME/nodo"                                     # repo de memoria del agente
RUT="$REPO/rutinas"                                   # scripts y topes (versionados)
GASTO="$REPO/GASTO-API.csv"                           # libro de gasto de API por sesión
TAREAS="$REPO/TAREAS.md"                              # cola de trabajo del agente
EST="$HOME/.local/state/nodo-ia"                      # estado volátil: logs, cola, marcas
COLA="$EST/cola"                                      # avisos que no salieron por falta de internet
LOG="$EST/rutinas.log"                                # bitácora técnica de las rutinas
TG_ENV="$HOME/.config/nodo-ia/telegram.env"           # TELEGRAM_TOKEN y TELEGRAM_CHAT_ID (600)
API_ENV="$HOME/.config/nodo-ia/anthropic.env"         # ANTHROPIC_API_KEY (600)
SELLO_RESPALDO=/var/lib/nodo-ia/ultimo-respaldo       # "epoch nombre tamaño", lo escribe respaldo-nodo (root)

. "$RUT/topes.env"                                    # topes de gasto y horarios (no secretos)
umask 077                                             # todo lo que se cree aquí es privado
mkdir -p "$COLA"                                      # asegura carpetas de estado
cd "$HOME"                                            # cwd propio (sudo -u puede dejar uno ilegible)

log() {                                               # log <texto>: una línea con fecha en rutinas.log
    printf '%s %s %s\n' "$(date '+%F %T')" "${0##*/}" "$*" >> "$LOG"
}

tg_enviar() {                                         # tg_enviar <texto>: 0 si Telegram lo aceptó
    [ -r "$TG_ENV" ] || { log "sin $TG_ENV"; return 1; }   # sin credenciales no hay envío
    (
        set +u; . "$TG_ENV"                           # carga token y chat (nunca se imprimen)
        [ -n "${TELEGRAM_TOKEN:-}" ] && [ -n "${TELEGRAM_CHAT_ID:-}" ] || exit 1
        printf 'url = "https://api.telegram.org/bot%s/sendMessage"\n' "$TELEGRAM_TOKEN" \
            | curl -fsS -m 20 -o /dev/null -K - \
                --data-urlencode "chat_id=${TELEGRAM_CHAT_ID}" \
                --data-urlencode "text=$1"            # el token va por stdin, no queda en ps
    )
}

encolar() {                                           # encolar <texto>: guarda el aviso para reintentar
    printf '%s' "$1" > "$COLA/$(date +%s%N).txt"      # nombre ordenable por tiempo
    log "aviso encolado (sin internet o Telegram caído)"
}

avisar() {                                            # avisar <texto>: envía, o encola si no hay red
    tg_enviar "$1" || encolar "$1"
}

vaciar_cola() {                                       # reenvía la cola en orden; se detiene al primer fallo
    local f
    for f in $(ls -1 "$COLA"/*.txt 2>/dev/null | LC_ALL=C sort); do
        if tg_enviar "$(cat "$f")"; then rm -f -- "$f"; log "aviso de la cola enviado"; else return 1; fi
    done
}

gasto_desde() {                                       # gasto_desde <AAAA-MM-DD>: suma US$ desde esa fecha
    awk -F, -v d="$1" 'NR>1 && $1>=d {s+=$6} END {printf "%.4f", s+0}' "$GASTO"
}

gasto_entre() {                                       # gasto_entre <desde> <hasta>: suma US$ en [desde, hasta]
    awk -F, -v a="$1" -v b="$2" 'NR>1 && $1>=a && $1<=b {s+=$6} END {printf "%.4f", s+0}' "$GASTO"
}

sesiones_en() {                                       # sesiones_en <AAAA-MM-DD>: sesiones registradas ese día
    awk -F, -v d="$1" 'NR>1 && $1==d && $3!="previo" {n++} END {print n+0}' "$GASTO"
}

pendientes() {                                        # imprime las tareas "- [ ]" de la sección Pendientes (sin el prefijo)
    awk '/^## /{sec=$0} sec=="## Pendientes" && /^- \[ \]/ {sub(/^- \[ \] */,""); print}' "$TAREAS" 2>/dev/null
}

menor() {                                             # menor <a> <b> ...: el mínimo de varios importes
    printf '%s\n' "$@" | sort -g | head -1
}

hace() {                                              # hace <segundos>: "3 h 12 min" legible
    local s=$1
    if   [ "$s" -lt 3600 ];  then echo "$((s/60)) min"
    elif [ "$s" -lt 86400 ]; then echo "$((s/3600)) h $(((s%3600)/60)) min"
    else                          echo "$((s/86400)) d $(((s%86400)/3600)) h"; fi
}

subir_repo() {                                        # sube main a GitHub; si GitHub tiene commits nuevos (PR fusionado), rebasa antes
    local i
    for i in 1 2 3; do
        if git -C "$REPO" pull -q --rebase --autostash 2>&1; then
            git -C "$REPO" push -q 2>&1 && return 0
        else
            git -C "$REPO" rebase --abort 2>/dev/null   # conflicto: no se pierde nada; el reporte avisa "commits sin subir"
            echo "subir_repo: conflicto al rebasar con origin; requiere al coordinador"; return 1
        fi
        sleep 30
    done
    return 1
}
