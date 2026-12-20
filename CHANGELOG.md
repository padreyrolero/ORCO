# Changelog de O.R.C.O.

## [2.23] — 2026-12-20 — Cada mundo, su partida; el móvil del jugador, más completo

### Contexto
Segunda ronda de pruebas con varios mundos y móviles conectados a la vez.

### Añadido
- **Peticiones al máster.** Desde el móvil, el jugador puede pedir **curarse** o **cambiar cualquier campo de su ficha** (lápiz ✎ en la ficha completa). En la Mesa aparece un aviso con **Aceptar / Rechazar**; al aceptar se aplica (PG en la iniciativa o el campo en la ficha). El daño sigue apuntándose al momento. En el «modo máster» del móvil los cambios son directos.
- **Mensajes secretos** en el chat: del jugador al máster y del máster a un jugador concreto. Solo los ven el máster, quien lo manda y su destinatario; la pantalla de la tele, nunca.
- **Modo oscuro en el móvil:** sigue el tema del teléfono y un botón ◐ cambia entre automático, oscuro y claro.
- **Ficha del móvil en dos pestañas:** «Ficha» (lo justo para jugar: PG, daño y curar, dados) y «Completa» (la ficha entera).
- La ficha completa del móvil muestra **todos los campos del sistema del mundo**, con sus grupos y tablas, y tiradas pulsables (ataque, salvaciones, daño de las armas).
- La imagen del turno activo se ve grande en la Mesa.
- **PNJ en la Mesa:** botón **«+ Nuevo»** en Jugadores → PNJs, y los PNJ del mundo se abren con un clic para verlos o editarlos (el editor rápido usa los campos de PNJ: CA, nivel, PG, GAC0, ataques).
- **🎲 PNJ rápido (d30):** el generador de personajes de las tablas d30 (con clase o con oficio, y ↻ para volver a tirar una línea) dentro de la Mesa; «Guardar como PNJ del mundo» pasa raza, clase, nivel, alineamiento, sexo, oficio, talante y características a la ficha y el resto al texto.

### Cambiado
- **Cada mundo tiene su propia iniciativa** (personajes, turno y ronda) **y su propio chat y tiradas**; al volver a un mundo, recuperas su partida. Ya no se crea el personaje de demostración «Goruk el Feroz».
- **Conectar jugadores:** el QR de la ficha pregunta siempre «¿Quién eres?» con los **PJ del mundo activo** (nunca monstruos). Si eliges uno que no está en la iniciativa, entra solo con sus PG y el máster le pone la iniciativa.

### Corregido
- Subir una imagen a una criatura del mundo no la guardaba en su ficha, así que no salía ni en la Mesa ni en la pantalla de jugadores.
- En el móvil, el chat aparecía debajo de la ficha al hacer scroll, y la ficha se salía por la derecha en pantallas estrechas.

### Ficheros modificados
- `d30/app.js`, `d30/estilo.css`, `d30/index.html`, `app.py`, `database/models/character.py`, `database/models/game_state.py`, `database/models/peticion.py` (nuevo), `database/seed.py`, `database/services/character_service.py`, `database/services/game_state_service.py`, `database/services/mundo_actual.py` (nuevo), `routes/api_characters.py`, `routes/api_peticiones.py` (nuevo), `routes/api_players.py`, `routes/api_table.py`, `routes/red.py`, `routes/views.py`, `static/css/ficha_pixel.css`, `static/css/themes/orco-base.css`, `static/css/themes/orco.css`, `static/js/ficha_pixel.js`, `static/js/table_feed.js`, `templates/master.html`, `templates/views/ficha_tablet.html`, `utils/sheet_summary.py`, `version.py`, `CHANGELOG.md`

## [2.22] — 2026-12-19 — Criaturas nuevas directas a la iniciativa

### Corregido
- Una criatura recién creada con «+ Nueva» **no se podía añadir a la iniciativa** hasta recargar la página, y su tarjeta seguía diciendo «sin datos todavía» aunque ya estuviera rellena. Ahora entra en la lista al crearla y la tarjeta se actualiza al guardar (DG y tamaño).
- Al añadir una criatura a la iniciativa se le ponían siempre **10 PG**: ahora toma los PG de su ficha.

### Añadido
- Campo **PG** en el editor rápido de criaturas.

### Ficheros modificados
- `routes/views.py`, `static/js/master.js`, `version.py`, `CHANGELOG.md`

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
