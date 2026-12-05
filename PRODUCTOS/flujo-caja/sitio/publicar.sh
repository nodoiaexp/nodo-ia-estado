#!/bin/bash
# publicar.sh — construye y sube el sitio a https://nodoiaexp.github.io (Hilo 05).
# Uso: NOMBRE="Jorge Iván" DOMICILIO="Ciudad, Estado" ~/nodo-ia-admin/sitio/publicar.sh
# Requiere: repo público nodoiaexp/nodoiaexp.github.io con la deploy key ~/.ssh/nodoiaexp_pages (escritura).
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
PY=${PY:-/tmp/claude-1000/-home-jorgeivan-nodo-ia-admin/fdcc0d73-7eb0-524e-b7d5-23b2e5b968b0/scratchpad/venv/bin/python}
[ -x "$PY" ] || { python3 -m venv .venv && .venv/bin/pip -q install markdown; PY=.venv/bin/python; }
S="ssh -i $HOME/.ssh/nodo_ia -o BatchMode=yes operador@192.168.100.50"
rm -rf fuente && mkdir -p fuente/NEGOCIO/legal fuente/PRODUCTOS/flujo-caja/sitio
$S 'sudo -n -u agente cat /home/agente/nodo/PRODUCTOS/flujo-caja/sitio/cuerpo.html' > fuente/PRODUCTOS/flujo-caja/sitio/cuerpo.html
$S 'sudo -n -u agente cat /home/agente/nodo/NEGOCIO/legal/aviso-privacidad.md' > fuente/NEGOCIO/legal/aviso-privacidad.md
"$PY" construir.py fuente pub
cd pub
[ -d .git ] || { git init -q -b main; git remote add origin git@github.com:nodoiaexp/nodoiaexp.github.io.git; }
git -c user.name="nodo-ia" -c user.email="nodoiaexp@gmail.com" add -A
git -c user.name="nodo-ia" -c user.email="nodoiaexp@gmail.com" commit -qm "Sitio $(date +%F)" || true
GIT_SSH_COMMAND="ssh -i $HOME/.ssh/nodoiaexp_pages -o IdentitiesOnly=yes" git push -u origin main
echo "Publicado: https://nodoiaexp.github.io (tarda 1-2 min la primera vez)"
