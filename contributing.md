# Cómo contribuir

¡Gracias por querer mejorar O.R.C.O.! Aquí tienes cómo puedes ayudar.

Este pequeño proyecto está pensado para ir creciendo de manera gradual. Puedes contribuir de la manera que prefieras. Ya sea sugiriendo nuevas mejoras,
creando monstruos o aportando mejoras al código.

## 👾 Añadir criaturas, conjuros y reglas

El Grimorio de la Mesa lee archivos Markdown de `resources/adnd2e/monsters/` (criaturas), `resources/adnd2e/spells/` (conjuros) y
`resources/adnd2e/rules/` (reglas). Esas carpetas vienen casi vacías a propósito: el contenido de los manuales tiene derechos de autor,
así que cada uno añade el suyo. Hay siete fichas de ejemplo (`ejemplo-*.md`) que puedes copiar, editar o borrar.

Una ficha de criatura es un `.md` con estos campos al principio y la descripción debajo:

```markdown
---
nombre: Perro de erial
ca: 7
dg: "1+1"
thac0: 19
ataques: 1
daño: "Mordisco 1d6"
movimiento: 150
px: 35
alineamiento: Neutral Puro
tamaño: M
---

# Perro de erial

## Descripción

Manadas semisalvajes que siguen a las caravanas. No atacan a un grupo sano; sí a un rezagado o herido.
```

- `dg` y `daño` van entre comillas dobles (pueden llevar `+` o `/`).
- Si un dato se desconoce, déjalo con `?`.
- `portrait_path` (opcional): ruta a una imagen o un vídeo corto de la criatura, por ejemplo `/static/uploads/videos/perro.mp4`.
- Para el bestiario que usan las tablas de encuentros del Mapa, mira `ejemplo/Partidas/AD&D/Aethelgard/Bestiario/LEEME.md`.

## 📖 Campañas (Markdown)

A diferencia del catálogo de monstruos (que exige el formato exacto de arriba), el explorador de la pestaña **"Campañas"** trabaja con **Markdown libre**: cualquier fichero `.md` que tengas en tu carpeta de campaña aparecerá en el árbol, sin necesidad de seguir ninguna plantilla.

Puntos a tener en cuenta:

- **Frontmatter opcional.** Si el fichero empieza con un bloque `---` en formato YAML (como los monstruos de arriba), se conserva al editar y guardar. Si no lo tiene, no pasa nada — no es obligatorio.
- **Carpetas hasta 2 niveles.** El explorador muestra subcarpetas dentro de tu campaña, pero solo baja 2 niveles de profundidad.
- **Edición con vista previa en vivo.** Al abrir una nota puedes editar el Markdown y ver el resultado renderizado (negritas, listas, tablas, código) sin salir de la pantalla.
- **Varias campañas a la vez.** Desde el botón **"+ Añadir campaña"** puedes registrar tantas carpetas como quieras, cada una en cualquier ruta de tu disco — por ejemplo, una carpeta distinta por partida o por grupo de juego. Quitar una campaña de la lista solo la desregistra: nunca borra los ficheros de esa carpeta.

Ejemplo mínimo de una nota de campaña (`sesion-01.md`):

```markdown
---
titulo: Sesión 1 — La taberna del Grifo Dorado
fecha: 2026-08-15
---

Los jugadores llegan a la taberna y conocen a **Alaric**, el tabernero.

- Pistas encontradas: mapa a medio quemar, moneda con símbolo extraño.
- Próxima sesión: seguir el rastro hacia el bosque de Kelthorne.
```