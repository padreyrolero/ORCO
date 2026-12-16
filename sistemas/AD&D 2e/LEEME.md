# AD&D 2e — sistema de juego de O.R.C.O.

Esta carpeta es un **sistema de juego**: qué dados se usan, cómo va la iniciativa, cómo se llaman las cosas (PG, CA…) y qué
datos lleva la ficha de un personaje. Está todo en `sistema.yaml`.

- En la carpeta `sistemas/` de O.R.C.O. están los sistemas **de serie**.
- En `<tus mundos>/Sistemas/` puedes guardar **los tuyos**; si tienen el mismo `id` que uno de serie, mandan los tuyos.
- Cada mundo lleva **su propia copia** en su carpeta `Sistema/`: cambiarla solo afecta a ese mundo.

## Editarlo a mano

`sistema.yaml` es texto. Cada campo de la ficha es una línea:

```yaml
- {clave: hp_max, nombre: PG Máx, tipo: numero}
```

- `clave`: el nombre del dato en el frontmatter de las fichas (sin espacios). Si la cambias, las fichas ya hechas no la encontrarán.
- `nombre`: lo que se ve en pantalla.
- `tipo`: `texto`, `numero`, `lista` (con `opciones: [...]`), `texto_largo` o `tabla` (con `columnas`).
- `grupo`: para juntar campos bajo un título en la ficha.

Si el fichero tiene un error, O.R.C.O. avisa por la consola y ese mundo usa el sistema de la biblioteca hasta que se arregle.
