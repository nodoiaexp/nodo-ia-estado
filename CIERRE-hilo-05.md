# CIERRE · Hilo 05 — Primer producto (tablero de flujo de caja)
Cerrado: 2026-12-04 21:25 (hora CDMX)

## Hecho
- **Producto S3**: tablero de flujo de caja a 12 meses, **MX$2,800 + IVA** (MX$3,248), anticipo 50 % SPEI + CFDI, 3 días hábiles. Definición en `NEGOCIO/s3-flujo-caja/ENTREGABLE.md`.
- **Plantilla y demo** en `PRODUCTOS/flujo-caja/` (xlsx, sin macros, Excel y Google Sheets; 264/275 fórmulas, 0 errores). Demo ficticio "La Esquina": abril en BAJO por ISR anual, cierre MX$107,950. Generador: `generar_tablero.py` (copia de la PC `~/nodo-ia-admin/producto-s3/`).
- **Página de venta publicada**: https://nodoiaexp.github.io + aviso de privacidad (responsable Jorge Iván Del Castillo Cruz; en la página solo ciudad y estado, domicilio completo a solicitud). Repo público `nodoiaexp/nodoiaexp.github.io`; se publica desde la PC con `~/nodo-ia-admin/sitio/publicar.sh` (deploy key `~/.ssh/nodoiaexp_pages`). Términos de servicio fuera de la página: van con cada cotización. Costo MX$0.
- **Captación** (`CAPTACION.md`, MX$0): red directa de Jorge por WhatsApp (no clientes de INSEINH), contadores, una publicación, grupos que lo permitan. Plantilla vacía gratis como imán. Revisión al día 14.
- **Cobro con tarjeta**: no se abre plataforma; S3 es B2B por SPEI. Se decide con el primer producto para personas.
- **Agente**: cola H05-1..8 (cuestionario, mensajes, QA, hallazgos, FAQ, giros, producto 2, revisión), hasta ~2026-12-08. Nueva sección "Para coordinador" en TAREAS.md (y regla en CLAUDE.md).
- **reporte-diario.sh** ahora también escribe `REPORTES/AAAA-MM.md` y lo sube (con candado para no chocar con sesiones) y cuenta las notas para coordinador.
- **Tailscale** en nodo-ia: tailnet de nodoiaexp@gmail.com, nodo-ia = **100.64.53.53**; SSH permitido en `tailscale0` (ufw), `--ssh=false`, `--accept-dns=false`. Celulares de Jorge en la misma tailnet. Llave pública de Termius del celular agregada a `~operador/.ssh/authorized_keys` (`termius-celular-jorge`).

## Pendiente
- Jorge: en login.tailscale.com/admin/machines → nodo-ia → **Disable key expiry** (hoy caduca 2027-06-03).
- Jorge: arrancar la captación (~75 min, MX$150/h) cuando el agente entregue `mensajes.md` (H05-2, 2026-12-05 16:00).
- Antes del primer anticipo: alta de actividades en el RFC (COBRO.md) y llenar `{{...}}` de la cotización.
- Tailscale no se respalda (estado en /var/lib/tailscale): tras restaurar, volver a `sudo tailscale up --hostname=nodo-ia --ssh=false --accept-dns=false`.

## LIBRO.csv (este hilo)
| Fecha | Concepto | Monto |
|---|---|---|
| 2026-12-04 | Trámites 22 min (20:39-21:01; datos del aviso, repo GitHub + deploy key) | MX$55.00 |
| 2026-12-04 | Técnico guiado 19 min (21:02-21:21; Tailscale celular + instalador root, Termius) | MX$57.00 |
| | **Mano de obra por pagar a Jorge (acumulado)** | **MX$1,541.00** |
| | **Capital por reintegrar** | **MX$2,080.00 + US$10.00** |
