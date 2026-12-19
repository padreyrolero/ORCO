# Changelog de O.R.C.O.

## [2.21] — 2026-12-19 — Crear criaturas en el bestiario y dirección de Tailscale con nombre

### Contexto
Arreglos salidos de la primera ronda de pruebas con un mundo de verdad.

### Añadido
- **Bestiario: botón «+ Nueva»** junto a «Importar». Pide el nombre, crea la criatura en el bestiario del mundo activo (sin mundo, en el del sistema), la coloca en la lista por orden alfabético y abre su ficha ya en modo edición.

### Corregido
- Las criaturas propias del mundo (las de la carpeta `Bestiario/` del mundo) se veían pero no se podían **editar ni borrar**: el editor las buscaba en el bestiario del sistema y respondía «No encontrado». Ahora se busca primero en el mundo y se guardan respetando el esquema de ficha del sistema.
- El editor rápido de criaturas salía con **texto oscuro sobre fondo oscuro** en el tema claro.
- **Jugadores desde fuera de casa:** en la consola, en `/jugadores` y en los códigos QR ahora aparece el nombre de Tailscale del equipo (`equipo.tailnet.ts.net`) en vez de su IP 100.x, si Tailscale está instalado.

### Ficheros modificados
- `routes/views.py`, `static/js/master.js`, `templates/master.html`, `utils/red_local.py`, `version.py`, `CHANGELOG.md`
