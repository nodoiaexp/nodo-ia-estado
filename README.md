# nodo — repositorio de estado del experimento nodo-ia

Aquí se guardan la **memoria y la contabilidad** del experimento nodo-ia: un mini PC
(Debian 13, Celeron N2840) donde trabaja de forma autónoma el usuario `agente`.

## Contenido

| Archivo / carpeta | Para qué sirve |
|---|---|
| `ESTADO.md` | Estado actual del nodo y del experimento |
| `DECISIONES.md` | Decisiones tomadas: fecha, decisión y motivo |
| `LIBRO.csv` | Libro contable: aportaciones, costos, ingresos y mano de obra |
| `BITACORA/` | Una nota por día con lo que se hizo |
| `PRODUCTOS/` | Lo que produzca el experimento |

## Regla

**Aquí nunca se guardan secretos**: ni tokens, ni contraseñas, ni llaves privadas,
ni archivos `.env`. `.gitignore` bloquea los casos comunes, pero la responsabilidad
es de quien hace el commit.
