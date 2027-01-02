# Herramientas en Apify

Proyecto vigente desde 2026-12-22 (aprobado por Jorge). Regla para construir: competidor directo con 10 o más usuarios en 30 días, licencia de la fuente con uso comercial y una tarea completa, no la copia de un registro.

## 1. company-website-finder: del nombre de la empresa a su sitio web

**Estado (2027-01-01, día 0):** [publicada](https://apify.com/nodo-ia/company-website-finder) a US$0.001 por sitio encontrado. Falta que Apify la liste en el buscador (hasta 3 días hábiles). Cortes: día 45 (2027-02-15), con menos de 3 usuarios externos se cambia de nicho una sola vez; día 90 (2027-04-01), con ingreso neto menor a 30 % del costo se para el gasto de IA.

**Prueba real parcial (2026-12-25).** Los registros responden bien, pero solo dieron sitio en 6 de 16 empresas; de 1,000 sociedades noruegas (AS), 69 traen sitio web. La API en vivo de Wikidata respondió 429 tras muy pocas consultas. Por eso se usa un índice propio, `data/index.sqlite`, que no se sube al repo.

**Por qué esta y no el verificador de empresas.** El 2026-12-23 los verificadores directos en la tienda (`ostrata/eu-company-check`, `malonestar/kyb-company-verifier`, `yodeling_november/eu-company-verification`) tenían 0 o 1 usuarios en 30 días: no cumplen la regla. Los buscadores de sitio web sí: 112 (`datagleaner`), 34 (`haketa`), 20 (`scrapesignal_labs`), 16 (`cybermax`), 14 (`hydrafetch`), 12 (`wildorigins`), 8 y 4.

**Fuentes y licencias (todas permiten uso comercial):** Wikidata CC0; Brreg de Noruega NLOD 2.0; PRH de Finlandia CC BY 4.0 (citar la fuente, sin usar su logo). Francia (Licence Ouverte 2.0) también lo permite, pero su registro no trae sitio web y marca empresas que se oponen al uso comercial: queda fuera.

**Privacidad:** no guarda contactos ni personas; omite negocios unipersonales noruegos (ENK).

**Probar sin red:** `python3 -m unittest` dentro de la carpeta (requiere `pip install -r requirements.txt`).

### Publicar
0. Armar el índice: `CONTACT=<contacto> python3 -m tools.build_index` (una consulta a la vez, con pausas; si se corta, repetir el comando y continúa). Renovarlo cada mes.
1. Con `APIFY_TOKEN` en el entorno, `python3 -m tools.deploy` sube el Actor como privado, lo construye y corre `tests/benchmark.csv`.
2. Publicar solo si de los encontrados al menos 95 % son correctos. Anotar aquí aciertos, errores, no encontrados, tiempo y costo.
3. Requisitos en la consola, que hace Jorge: perfil público, datos de cobro y aceptar los términos de la tienda. Apify también exige `.actor/output_schema.json`. `python3 -m tools.publish --yes` pone el precio y la hace pública. Precio: evento `website-found`, US$0.001 por sitio encontrado; no encontrado, gratis. Mantenerlo solo si el cómputo cuesta menos de 25 % del ingreso.
4. Revisar la ficha en una ventana privada.

### Medición y soporte
`rutinas/apify.sh` corre una vez al día después del reporte, sin costo de IA. Avisa por Telegram el primer usuario, un problema reportado o una falla, y manda el resumen los domingos (serie en `medicion.csv`). `rutinas/apify.sh --ver` imprime los datos del momento.

Plazos de Apify: 14 días para un problema reportado, 3 días hábiles para lo que pida Apify, 14 días de aviso antes de subir el precio.

### Listas de prueba
En `company-website-finder/tests/`: `benchmark.csv` (32), `benchmark2.csv` (42) y `benchmark3.csv` (48) sirven para corregir. `holdout.csv` (59) decide: se escribe antes de correrla y, si se ajusta el código con ella, pasa a ser de corrección y se escribe otra.

| Fecha | Lista | Correctos / encontrados | No encontrados | Costo | Segundos |
|---|---|---|---|---|---|
| 2026-12-26 | benchmark, v1 | 22 / 28 (79 %) | 2 | US$0.0006 | 24 |
| 2026-12-26 | benchmark, v2 (en nodo-ia) | 29 / 29 | 1 | | |
| 2026-12-26 | benchmark2 como lista nueva, v2 (en nodo-ia) | 33 / 36 (92 %) | 4 | | |
| 2026-12-26 | benchmark3 como lista nueva, v3 (en nodo-ia) | 41 / 44 (93 %) | 2 | | |
| 2026-12-26 | holdout, lista nueva, v4 (en nodo-ia) | 48 / 50 (96 %) | 7 | | |
| 2026-12-26 | holdout, v4 (en Apify) | 49 / 51 (96 %) | 6 | US$0.0007 | 45 |
| 2027-01-01 | holdout, v4 con esquema de salida (en Apify) | 50 / 52 (96 %) | 5 | US$0.0005 | 43 |

La v1 fallaba al elegir entre varios sitios de la misma empresa (`de.delta.com`, `equinor.ar`). Ahora prefiere el dominio principal. La v2 fallaba con homónimos de otro país y con empresas que Wikidata solo lista con una tienda o un dominio nacional. La v3 cambiaba el sitio correcto por la versión del país desde donde corría.

Errores conocidos de la v4: Red Bull (dio el equipo de carreras, sin advertencia), Rolls-Royce Holdings (dio la marca de autos, marcado como ambiguo) y Liverpool (dio el sitio corporativo). Con 50 sitios la muestra es chica: el acierto real puede quedar algo abajo de 95 %.
