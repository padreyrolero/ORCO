# Bestiario de ejemplo

`bestiario_es.json` trae solo las criaturas originales de Aethelgard. **Las criaturas con estadísticas de manuales comerciales (Kobold, Orco, Ogro…) no se incluyen**: las tablas de encuentros las nombran y ORCO las acepta igualmente, con valores por defecto (1 DG), hasta que añadas tu ficha.

## Cómo añadir las tuyas

1. Copia `bestiario_PLANTILLA.json` a `bestiario_es.json` (o añade sus entradas a la lista que ya tengas).
2. Cambia los datos por los de tu criatura. Cada entrada es un objeto con estos campos:

| Campo | Qué es |
|---|---|
| `nombre` | Nombre tal como aparece en las tablas de encuentros. Si lleva paréntesis, ORCO también busca sin ellos |
| `carpeta` | Agrupación libre (solo para ordenar) |
| `hd_texto`, `pg_dado`, `pg_medio` | Dados de golpe como texto, dado de PG (`2d8`) y PG medios |
| `hd_salv` | Dados de golpe usados para la tirada de salvación |
| `ca`, `thac0`, `mov` | Clase de armadura, THAC0 y movimiento |
| `ataques` | Texto libre con los ataques y su daño |
| `moral`, `xp`, `alineamiento`, `apariciones`, `tamano`, `notas` | Datos de apoyo para la mesa |

3. Reinicia ORCO. Para usar un fichero en otra ruta: variable de entorno `ORCO_BESTIARIO`.
