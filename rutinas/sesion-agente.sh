#!/bin/bash
# sesion-agente.sh — una sesión de trabajo de Claude Code como agente, con topes de gasto (Hilo 03).
# Cron la lanza a las 10:00 y 16:00. Solo trabaja si hay una tarea "- [ ]" en TAREAS.md.
# Antes de gastar revisa: calor (guardián), saldo, tope del día y del mes, e internet.
set -uo pipefail
. "$(dirname "$(readlink -f "$0")")/comun.sh"

exec 9> "$EST/sesion.lock"; flock -n 9 || { log "ya hay una sesión corriendo"; exit 0; }   # nunca dos a la vez
HOY=$(date +%F); MES=$(date +%Y-%m-01)

# --- Tarea: la primera pendiente ---
TAREA=$(pendientes | head -1)
[ -n "$TAREA" ] || { log "sin tareas pendientes: no se gasta nada"; exit 0; }

# --- Candados antes de gastar ---
[ "$(cat /var/lib/guardian/estado 2>/dev/null)" != pausado ] || { log "guardián en pausa por calor"; exit 0; }
G_HOY=$(gasto_desde "$HOY"); G_MES=$(gasto_desde "$MES"); G_TOT=$(gasto_desde 0000-00-00)
SALDO=$(awk -v a="$SALDO_INICIAL_USD" -v b="$G_TOT" 'BEGIN {printf "%.4f", a-b}')
R_DIA=$(awk -v t="$TOPE_DIA_USD" -v g="$G_HOY" 'BEGIN {printf "%.4f", t-g}')    # lo que queda hoy
R_MES=$(awk -v t="$TOPE_MES_USD" -v g="$G_MES" 'BEGIN {printf "%.4f", t-g}')    # lo que queda este mes
R_SALDO=$(awk -v s="$SALDO" -v r="$RESERVA_MIN_USD" 'BEGIN {printf "%.4f", s-r}')   # saldo sobre la reserva
TOPE=$(menor "$TOPE_SESION_USD" "$R_DIA" "$R_MES" "$R_SALDO")                    # presupuesto de esta sesión
if awk -v t="$TOPE" 'BEGIN {exit !(t<0.02)}'; then                               # menos de 2 centavos: no vale la pena
    log "sin presupuesto (hoy $G_HOY, mes $G_MES, saldo $SALDO)"
    [ -e "$EST/sin-presupuesto-$HOY" ] || { avisar "[nodo-ia] Sesión omitida: sin presupuesto (hoy US\$$G_HOY, mes US\$$G_MES, saldo est. US\$$SALDO)."; touch "$EST/sin-presupuesto-$HOY"; }
    exit 0
fi
curl -sS -m 10 -o /dev/null https://api.anthropic.com/ 2>/dev/null || { log "sin internet: sesión pospuesta"; exit 0; }

# --- Sesión ---
set -a; . "$API_ENV"; set +a                          # ANTHROPIC_API_KEY (no se imprime)
REV_RUT=$(git -C "$REPO" rev-parse HEAD:rutinas)      # huella de rutinas/ para detectar cambios del agente
PROMPT="Tarea de hoy ($HOY): $TAREA
Sigue CLAUDE.md. Presupuesto de esta sesión: US\$$TOPE. Al terminar: marca la tarea como [x] en TAREAS.md
(o déjala [ ] con una nota si no se pudo) y agrega a BITACORA/$HOY.md qué hiciste, qué quedó y qué sigue.
No hagas commit: lo hace la rutina."
INICIO=$(date +%H:%M)
cd "$REPO"
SALIDA=$(timeout "$DURACION_MAX" claude -p "$PROMPT" \
    --model "$MODELO" \
    --max-budget-usd "$TOPE" \
    --max-turns "$MAX_TURNOS" \
    --output-format json \
    --permission-mode acceptEdits \
    --allowedTools "Read" "Glob" "Grep" "Edit" "Write" "Bash(git status:*)" "Bash(git diff:*)" "Bash(git log:*)" "Bash(ls:*)" "Bash(date:*)" "Bash(df:*)" "Bash(python3 PRODUCTOS/flujo-caja/qa_tablero.py:*)" \
    --disallowedTools "WebSearch" "WebFetch" "Edit(./rutinas/**)" "Write(./rutinas/**)" "Edit(./LIBRO.csv)" "Write(./LIBRO.csv)" "Edit(./GASTO-API.csv)" "Write(./GASTO-API.csv)" \
    < /dev/null 2> "$EST/ultima-sesion.err")
RC=$?

# --- Contabilidad: si no hay JSON (corte por tiempo), se asume el tope completo para no subestimar ---
COSTO=$(jq -r '.total_cost_usd // empty' <<< "$SALIDA" 2>/dev/null)
TURNOS=$(jq -r '.num_turns // 0' <<< "$SALIDA" 2>/dev/null)
RES=$(jq -r '.subtype // "sin_json"' <<< "$SALIDA" 2>/dev/null); RES=${RES:-sin_json}
[ "$RC" = 124 ] && RES="corte_tiempo"
[ -n "$COSTO" ] || { COSTO=$TOPE; RES="$RES(estimado)"; }
COSTO=$(printf "%.4f" "$COSTO")                       # 4 decimales para mensajes y commits
TAREA_CSV=$(tr -d ',"\n' <<< "$TAREA" | cut -c1-80)    # sin comas para no romper el CSV
printf '%s,%s,%s,%s,%s,%.6f,%s\n' "$HOY" "$INICIO" "$TAREA_CSV" "$MODELO" "${TURNOS:-0}" "$COSTO" "$RES" >> "$GASTO"
jq -r '.result // empty' <<< "$SALIDA" 2>/dev/null | tail -c 3000 > "$EST/ultima-sesion.txt"   # respuesta final, para revisar
log "sesión: $RES, US\$$COSTO, $TURNOS turnos, rc $RC"

# --- El agente no puede cambiar sus topes ni scripts: si tocó rutinas/, se revierte ---
if ! git diff --quiet HEAD -- rutinas || [ -n "$(git ls-files --others --exclude-standard rutinas)" ]; then
    git checkout -- rutinas; git clean -fdq -- rutinas
    avisar "[nodo-ia] ⚠️ La sesión intentó cambiar rutinas/ (topes o scripts). Se revirtió."
fi

# --- Commit y push (el internet se cae a ratos: 3 intentos; si no, sube en la siguiente) ---
git add -A
git commit -qm "Sesión agente $HOY $INICIO: $TAREA_CSV (US\$$COSTO)" || true
subir_repo 2>>"$EST/ultima-sesion.err"

# --- Avisos ---
case "$RES" in success) ;; *) avisar "[nodo-ia] Sesión $INICIO terminó como $RES (US\$$COSTO): $TAREA_CSV" ;; esac
G_MES=$(gasto_desde "$MES")
if awk -v g="$G_MES" -v t="$TOPE_MES_USD" -v p="$ALERTA_PCT" 'BEGIN {exit !(100*g/t>=p)}' && [ ! -e "$EST/alerta-mes-$MES" ]; then
    avisar "[nodo-ia] Gasto del mes US\$$G_MES: ya pasó el $ALERTA_PCT % del tope de US\$$TOPE_MES_USD."
    touch "$EST/alerta-mes-$MES"
fi
