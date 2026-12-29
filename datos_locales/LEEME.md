# Datos locales de reglas (no se publican)

O.R.C.O. trae unas tablas de **ejemplo** de AD&D 2ª edición (en `sistemas/AD&D 2e/Tablas de referencia/`), inventadas y
simplificadas: GAC0 por nivel, ajustes de cada característica, habilidades de ladrón, razas, clases… Las tablas completas
proceden de manuales con derechos de autor, así que cada usuario pone las suyas, y nunca van al repositorio.

## Cómo usar las tuyas (recomendado: tablas de referencia)

Cada tabla es una nota Markdown con una tabla dentro. Se ven y se editan en **Ajustes → Sistema → Tablas de referencia**,
y también en Obsidian.

1. Copia la carpeta `sistemas/AD&D 2e/Tablas de referencia/` a una carpeta tuya, fuera de O.R.C.O. y de tu vault si
   no quieres verlas allí, con este nombre: `<tu carpeta>/adnd2e/`.
2. Cambia los valores de cada nota por los de tu manual (sin cambiar los nombres de las notas ni de las columnas).
3. En el `.env`: `ORCO_TABLAS_PRIVADAS=<tu carpeta>` y reinicia O.R.C.O.

Las tablas se leen en capas, y cada una manda sobre la anterior: las de serie (ejemplo) → las privadas → las de un mundo
(si en un mundo editas una tabla, ese mundo tiene su propia copia en `Sistema/Tablas de referencia/`).

## Si ya las tenías en el formato de antes

Antes se ponían como variables de Python en `datos_locales/adnd2e_completo.py` (esta carpeta está ignorada por git).
Sigue funcionando tal cual, pero conviene pasarlas a tablas:

    python tools/convertir_tablas_adnd2e.py <tu carpeta>

y después `ORCO_TABLAS_PRIVADAS=<tu carpeta>` en el `.env`. Con otra ruta para el fichero antiguo: variable de entorno
`ORCO_DATOS_ADND2E`. Ese fichero se ejecuta como código Python en tu propio equipo: no pongas en él nada que no hayas
escrito o revisado tú.
