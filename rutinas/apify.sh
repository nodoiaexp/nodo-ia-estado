#!/bin/bash
# apify.sh — vigila la herramienta publicada en Apify. Costo de API cero; lo llama reporte-diario.sh una vez al día.
# Telegram solo si hay algo que saber: problema reportado, primer usuario, herramienta caída; y el resumen del domingo.
# El domingo agrega una línea a PRODUCTOS/apify/medicion.csv y la sube. Con --ver solo imprime los datos.
set -uo pipefail
. "$(dirname "$(readlink -f "$0")")/comun.sh"

ACTOR="nodo-ia~company-website-finder"
API="https://api.apify.com/v2"
APIFY_ENV="$HOME/.config/nodo-ia/apify.env"           # APIFY_TOKEN (600)
MEDICION="$REPO/PRODUCTOS/apify/medicion.csv"
ANTES="$EST/apify-ultimo"                             # "usuarios problemas fallas" de la última revisión
DIA0=2027-01-01                                       # publicación; cortes: día 45 y día 90

leer() {                                              # leer <ruta>: GET con el token por stdin, no queda en ps
    ( set +u; . "$APIFY_ENV"; printf 'header = "Authorization: Bearer %s"\n' "$APIFY_TOKEN" \
        | curl -fsS -m 30 -K - "$API/$1" ) 2>>"$LOG"
}

read -r U0 P0 F0 2>/dev/null < "$ANTES" || { U0=0; P0=0; F0=0; }

# Usuarios sin contarnos a nosotros, usuarios de 30 días, corridas totales y si sigue pública
DATOS=$(leer "acts/$ACTOR" | python3 -c '
import json, sys
d = json.load(sys.stdin)["data"]; s = d["stats"]
print(max(s["totalUsers"] - 1, 0), s["totalUsers30Days"], s["totalRuns"], int(d["isPublic"]), d["id"])' 2>>"$LOG")
if [ -n "$DATOS" ]; then
    read -r USUARIOS U30 CORRIDAS PUBLICA ID <<< "$DATOS"
    PROBLEMAS=$(leer "actor-issues?actorId=$ID" | python3 -c '
import json, sys
d = json.load(sys.stdin)["data"]
print(d.get("total", len(d["items"])))' 2>>"$LOG")
fi

if [ -z "$DATOS" ] || [ -z "${PROBLEMAS:-}" ]; then   # avisa al segundo día seguido: un corte de internet no es falla
    log "apify: no se pudo leer"
    [ "${1:-}" = --ver ] && { echo "No se pudo leer Apify; ver $LOG"; exit 1; }
    F0=$((F0 + 1)); echo "$U0 $P0 $F0" > "$ANTES"
    [ "$F0" != 2 ] || avisar "[nodo-ia] ⚠️ Llevo 2 días sin poder leer los datos de Apify. Lo revisa el coordinador; no tienes que hacer nada."
    exit 0
fi

if [ "${1:-}" = --ver ]; then
    echo "usuarios externos $USUARIOS · últimos 30 días $U30 · corridas $CORRIDAS · pública $PUBLICA · problemas $PROBLEMAS"
    exit 0
fi

[ "$PUBLICA" = 1 ] || avisar "[nodo-ia] ⚠️ La herramienta de Apify ya no está pública. Revisa si Apify mandó un correo a la cuenta del experimento."
[ "$PROBLEMAS" -le "$P0" ] || avisar "[nodo-ia] Un usuario reportó un problema en la herramienta de Apify ($PROBLEMAS en total). Hay 14 días para contestar; lo atiende el coordinador."
[ "$U0" != 0 ] || [ "$USUARIOS" = 0 ] || avisar "[nodo-ia] 🎉 La herramienta de Apify ya tiene usuarios externos: $USUARIOS."
echo "$USUARIOS $PROBLEMAS 0" > "$ANTES"

if [ "$(date +%u)" = 7 ]; then
    DIA=$(( ($(date -d "$(date +%F)" +%s) - $(date -d "$DIA0" +%s)) / 86400 ))
    avisar "[nodo-ia] Semana en Apify (día $DIA de 90)
Usuarios externos: $USUARIOS en total, $U30 en 30 días (meta al día 45: 3)
Corridas: $CORRIDAS en total, incluye 13 de prueba
Problemas reportados: $PROBLEMAS
Ingresos: se ven en Apify, Insights"
    (
        flock -w 120 9 || { log "repo ocupado: medición no escrita"; exit 0; }
        cd "$REPO" && echo "$(date +%F),$USUARIOS,$U30,$CORRIDAS,$PROBLEMAS" >> "$MEDICION" \
            && git add "$MEDICION" && git commit -qm "Medición de Apify $(date +%F)" -- "$MEDICION" && subir_repo 2>>"$LOG"
    ) 9> "$EST/sesion.lock"
fi
log "apify: $USUARIOS usuarios, $PROBLEMAS problemas"
