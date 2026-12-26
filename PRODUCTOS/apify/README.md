# Herramientas en Apify

Proyecto vigente desde 2026-12-22 (aprobado por Jorge). Regla para construir: competidor directo con 10 o más usuarios en 30 días, licencia de la fuente con uso comercial y una tarea completa, no la copia de un registro.

## 1. company-website-finder: del nombre de la empresa a su sitio web

**Estado:** construida; faltan armar el índice, la prueba completa con datos reales y la cuenta de Apify.

**Prueba real parcial (2026-12-25).** Los registros responden bien, pero solo dieron sitio en 6 de 16 empresas; de 1,000 sociedades noruegas (AS), 69 traen sitio web. La API en vivo de Wikidata respondió 429 tras muy pocas consultas. Por eso se usa un índice propio, `data/index.sqlite`, que no se sube al repo.

**Por qué esta y no el verificador de empresas.** El 2026-12-23 los verificadores directos en la tienda (`ostrata/eu-company-check`, `malonestar/kyb-company-verifier`, `yodeling_november/eu-company-verification`) tenían 0 o 1 usuarios en 30 días: no cumplen la regla. Los buscadores de sitio web sí: 112 (`datagleaner`), 34 (`haketa`), 20 (`scrapesignal_labs`), 16 (`cybermax`), 14 (`hydrafetch`), 12 (`wildorigins`), 8 y 4.

**Fuentes y licencias (todas permiten uso comercial):** Wikidata CC0; Brreg de Noruega NLOD 2.0; PRH de Finlandia CC BY 4.0 (citar la fuente, sin usar su logo). Francia (Licence Ouverte 2.0) también lo permite, pero su registro no trae sitio web y marca empresas que se oponen al uso comercial: queda fuera.

**Privacidad:** no guarda contactos ni personas; omite negocios unipersonales noruegos (ENK).

**Probar sin red:** `python3 -m unittest` dentro de la carpeta (requiere `pip install -r requirements.txt`).

### Publicar
0. Armar el índice: `python3 -m tools.build_index` (una consulta a la vez, con pausas; si se corta, repetir el comando y continúa). Renovarlo cada mes.
1. Subir con `apify push` y correr en Apify la lista de prueba de abajo (256 MB).
2. Publicar solo si de los encontrados al menos 95 % son correctos. Anotar aquí aciertos, errores, no encontrados, tiempo y costo.
3. Precio: evento `website-found`, US$0.001 por sitio encontrado; no encontrado, gratis. Mantenerlo solo si el cómputo cuesta menos de 25 % del ingreso.
4. Marcar pública, con categoría de generación de prospectos, y revisar la ficha en una ventana privada.

### Lista de prueba (respuesta esperada)
| Empresa | Dominio |
|---|---|
| Marimekko \| FI | marimekko.com |
| Fiskars \| FI | fiskarsgroup.com o fiskars.com |
| Equinor ASA \| NO | equinor.com |
| Orkla ASA \| NO | orkla.com o orkla.no |
| Tomra Systems ASA \| NO | tomra.com |
| Siemens \| DE | siemens.com |
| Danone \| FR | danone.com |
| Grupo Bimbo \| MX | grupobimbo.com |
| Cemex \| MX | cemex.com |
| Delta Air Lines \| US | delta.com |
| Tiffany & Co. \| US | tiffany.com |
| Blue Bottle Coffee \| US | bluebottlecoffee.com |
| Empresa Inventada Zyxqv \| MX | no encontrado |
