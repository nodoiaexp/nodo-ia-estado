# Respaldos de nodo-ia: cómo funcionan y cómo restaurar (Hilo 02)

Sin secretos. La llave privada de descifrado vive solo en la PC Ubuntu:
`~/.local/share/nodo-ia/respaldo-age.key` (600). Si se pierde esa PC, nodo-ia sigue vivo: se genera
una llave nueva y se reemplaza `/etc/nodo-ia/respaldo.pub` (los respaldos viejos quedan ilegibles).

## Qué se respalda y dónde

| Qué | Dónde | Frecuencia / retención |
|---|---|---|
| /etc, /usr/local, /var/lib/guardian, crontabs, /root, homes de operador y agente (sin cachés ni binarios de Claude Code), lista de paquetes, unidades habilitadas, repo del agente (bundle + árbol de trabajo) | `nodo-ia:/var/backups/nodo-ia/nodo-ia-AAAAMMDD-HHMM.tar.zst.age` (cifrado con age) | Diario 03:30 (`respaldo.timer`, Persistent). 7 últimos + 4 domingos |
| Copia de lo anterior | PC Ubuntu `~/respaldos/nodo-ia/` | Timer de usuario cada 6 h con sesión abierta; 35 días, mínimo 10 copias |
| Repo nodo-ia-estado | GitHub nodoiaexp/nodo-ia-estado | En cada push del agente |

Falla del respaldo → aviso por Telegram y `journalctl -t respaldo` (como root).

## Sudo acotado (`/etc/sudoers.d/operador-acotado`)
- Sin contraseña como root: solo `/usr/local/sbin/respaldo-nodo` y `/usr/local/sbin/manifiesto-nodo`, sin argumentos.
- Sin contraseña como `agente` (sin privilegios): cualquier comando (`sudo -u agente ...`).
- Todo lo demás como root pide la contraseña de operador (Jorge). Ampliar la lista también.
- La llave `~/.ssh/nodo_ia_respaldo` de la PC está forzada a `servir-respaldo` (solo `listar` / `enviar <archivo>`), desde la LAN.

## Prueba de restauración (repetir cada mes y tras cambios grandes)
```bash
~/nodo-ia-admin/respaldo/pc/prueba-restauracion.sh --fresco   # respaldo nuevo + copia + prueba en RAM
```
Reporte en `~/nodo-ia-admin/respaldo/pruebas/`. Debe terminar en `RESULTADO: N OK, 0 FALLA`.

## Restaurar un archivo suelto (nodo-ia sano)
```bash
# En la PC: descifra el respaldo y extrae solo lo necesario a RAM (ejemplo: guardian.sh)
W=$(mktemp -d /dev/shm/rest.XXXX)
age -d -i ~/.local/share/nodo-ia/respaldo-age.key ~/respaldos/nodo-ia/<archivo>.tar.zst.age | zstd -dq | tar -x -C "$W" usr/local/sbin/guardian.sh
scp "$W/usr/local/sbin/guardian.sh" operador@192.168.100.50:   # luego, con contraseña: sudo install -m 755 ~/guardian.sh /usr/local/sbin/
rm -rf "$W"
```

## Restauración total (SSD muerto o equipo nuevo)
1. Instalar Debian 13 netinst como en el Hilo 01 (F1–F2): usuario `operador`, sin escritorio, SSH server. Reservar la IP 192.168.100.50.
2. En la PC: descifrar el respaldo más reciente a RAM y mandarlo al nodo **sin escribir los secretos en el disco de la PC**:
   ```bash
   age -d -i ~/.local/share/nodo-ia/respaldo-age.key ~/respaldos/nodo-ia/<archivo>.tar.zst.age \
     | ssh operador@192.168.100.50 'umask 077; mkdir -p ~/rest && zstd -dq | tar -x -C ~/rest'
   ```
3. En nodo-ia (con contraseña): paquetes
   `sudo apt-get install -y $(cat ~/rest/meta/apt-manual.txt)`.
4. Copiar selectivamente (NO sobrescribir /etc completo: cambian UUIDs de disco y machine-id):
   `/etc/ssh` (incluye llaves de host: la huella no cambia), `/etc/ufw`, `/etc/guardian`, `/etc/nodo-ia`,
   `/etc/sudoers.d/operador-acotado` (validar con `visudo -cf`), `/etc/systemd/system/{guardian,respaldo}.*`,
   `/etc/systemd/journald.conf.d`, configuración de zram, `/etc/apt/apt.conf.d` (actualizaciones automáticas), `/usr/local`.
   En `/etc/fstab` solo reponer las opciones `noatime,commit=60` sobre los UUID nuevos; no copiar el archivo.
5. Usuario agente: `useradd -m agente`, copiar `~/rest/home/agente` (incluye `.ssh/nodo_ia_estado` y `*.env`, 600),
   `git clone ~/rest/meta/nodo.bundle /home/agente/nodo`, `git remote set-url origin git@github.com:nodoiaexp/nodo-ia-estado.git`,
   `git pull` (GitHub puede tener commits más nuevos), reinstalar Claude Code (instalador oficial, canal stable).
6. `systemctl daemon-reload && systemctl enable --now guardian.timer respaldo.timer`; reactivar watchdog (Hilo 01 F6).
7. Verificar: `ssh` con llave, `ufw status`, prueba de aviso del guardián, `sudo -n /usr/local/sbin/respaldo-nodo`,
   y `prueba-restauracion.sh --fresco` desde la PC. Borrar `~/rest` al terminar.

Tiempo estimado con Jorge al teclado: ~2 h (técnico guiado).
