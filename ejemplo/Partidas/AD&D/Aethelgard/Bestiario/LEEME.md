# Bestiario de ejemplo

Cada criatura es **un fichero Markdown** con el nombre de la criatura (`Eco de Pesadilla.md`). Arriba, entre las líneas `---`,
van sus datos; debajo, texto libre. Se editan igual en O.R.C.O. que en Obsidian, y se enlazan con `[[Eco de Pesadilla]]`.

Aquí solo vienen las criaturas originales de Aethelgard. **Las de manuales comerciales (Kobold, Orco, Ogro…) no se incluyen**: las
tablas de encuentros las nombran y O.R.C.O. las acepta igualmente, con valores por defecto (1 DG), hasta que añadas tu ficha.

## Cómo añadir las tuyas

Copia `_Plantilla de criatura.md` con el nombre de tu criatura y cambia sus datos. Qué es cada uno lo define el sistema del mundo
(`Sistema/sistema.yaml`, ficha «criatura»):

| Dato | Qué es |
|---|---|
| `nombre` | Como aparece en las tablas de encuentros. Si lleva paréntesis, O.R.C.O. también busca sin ellos |
| `dg`, `pg_dado`, `pg_medio` | Dados de golpe, dado de PG (`2d8`; es el que se tira al llevarla a la Mesa) y PG medios |
| `ca`, `thac0`, `ataques`, `daño` | Clase de armadura, GAC0, ataques y daño |
| `movimiento`, `moral`, `salva_como`, `px` | Movimiento, moral, como cuántos DG salva y PX que da |
| `categoria`, `alineamiento`, `aparicion`, `tamaño` | Datos de apoyo |

Los ficheros que empiezan por `_` (como la plantilla) no salen en el bestiario.

## Foundry

La macro de Foundry importa un `bestiario_es.json`. O.R.C.O. lo genera desde estas fichas: `/api/mundos/bestiario-foundry.json`.
