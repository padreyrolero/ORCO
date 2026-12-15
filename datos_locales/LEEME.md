# Datos locales de reglas (no se publican)

O.R.C.O. trae unas tablas de **ejemplo** de AD&D 2ª edición (en `systems/adnd2e_data.py`), inventadas y simplificadas.
Las tablas completas proceden de manuales con derechos de autor, así que cada usuario pone las suyas aquí.

## Cómo usar las tuyas

1. Crea `datos_locales/adnd2e_completo.py` (esta carpeta está ignorada por git).
2. Define en él las mismas variables que en `systems/adnd2e_data.py`, con tus datos: `RAZAS_ADND2E`, `CLASES_ADND2E`,
   `HABILIDADES_CLASE`, `CONJUROS_SLOTS_MAGO`, `GAC0_POR_NIVEL`, `FUE_DERIVADOS`, `PERICIAS_LADRON_BASE`…
   Solo hace falta definir las que quieras cambiar; el resto sigue con el ejemplo.
3. Reinicia O.R.C.O. Para usar otra ruta: variable de entorno `ORCO_DATOS_ADND2E`.

El fichero se ejecuta como código Python en tu propio equipo: no pongas aquí nada que no hayas escrito o revisado tú.
