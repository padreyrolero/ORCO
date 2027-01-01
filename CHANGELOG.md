# Changelog de O.R.C.O.

## [2.39] — 2027-01-01 — Pestaña Escenario: lo que ven y lo que oyen, y escenas

### Contexto
Lo multimedia de la Mesa estaba repartido en tres sitios que no se hablaban: una fila de botones sueltos arriba (imagen, vídeo, YouTube, negro, limpiar), una pestaña Web casi vacía y una pestaña Audio con todo apilado, donde además se mezclaban imágenes y vídeos para la tele. Ahora todo está en una sola pestaña pensada para montar la escena.

### Añadido
- **Pestaña «🎬 Escenario»** en el centro de la Mesa (sustituye a Web y Audio), con dos carriles:
  - **Tele · lo que ven:** una miniatura de **lo que hay ahora en la pantalla de jugadores** (con «Negro» y «Quitar»); una caja para **pegar un enlace o soltar un fichero** que reconoce imagen, vídeo, YouTube o web y abre una ficha con vista previa, **nombre y descripción** para proyectarlo ya o **guardarlo en la biblioteca**; **📂 Explorar**, que recorre por carpetas las imágenes y vídeos del mundo y lo ya subido; y la **biblioteca en rejilla con miniaturas** (un clic proyecta, lo puesto sale marcado; ✏ renombra y ✕ quita), siempre con Iniciativa, Mapa de hexes y Pizarra.
  - **Sonido · lo que oyen:** el reproductor; **ambientes en botones grandes** (Combate, Exploración, Tensión, Ciudad, Mazmorra, Descanso, Ambiente) que ponen una pista de ese ambiente **con fundido**; **efectos** (las pistas etiquetadas «Efectos») que suenan **encima** de la música sin cortarla; y, plegados, todas las pistas con sus etiquetas y listas, y YouTube solo audio.
- **Escenas:** «+ Guardar lo de ahora» guarda lo que hay en la tele, el ambiente que suena y la antorcha; un clic en la escena lo vuelve a montar todo a la vez. Se guardan por mundo.
- **Volver a reproducir:** con un vídeo o un YouTube en la tele, «↻ Volver a reproducir» lo pone otra vez desde el principio.
- **Sonido en la tele:** si el navegador de la pantalla de jugadores aún no deja sonar (nadie la ha tocado), los vídeos, YouTube y el audio arrancan en silencio con el aviso «Toca la pantalla para activar el sonido»; un toque y suenan, y lo siguiente ya suena directo.
- **Iniciativa:** los monstruos con 0 PV o menos siguen en la lista, pero su turno se salta (los PJ, nunca).
- Indexador de manuales: `--pdf NOMBRE` (con `--folder`) para indexar un solo PDF.

### Cambiado
- La **antorcha** pasa a la cabecera de la Mesa, junto a la ronda.
- El reproductor de música hace **fundido** al cambiar de pista.
- Los **vídeos proyectados** se reproducen una vez (antes, en bucle).
- **Retratos en vídeo:** en la lista de la pantalla de iniciativa y en la ficha del turno de la Mesa se ve su primer fotograma, quieto; el retrato grande del turno se reproduce una vez al llegarle el turno.

### Corregido
- Mandar el mismo vídeo dos veces a la tele lo dejaba parado.
- YouTube en la tele no arrancaba si no se había tocado la pantalla de jugadores.
- La ficha del turno de la Mesa enseñaba una imagen rota con los retratos en vídeo.

### Ficheros modificados
- Nuevos: `static/js/escenario.js`, `static/css/escenario.css`, `routes/api_escenas.py`
- `templates/master.html`, `static/js/master.js`, `static/js/player.js`, `templates/player.html`, `static/css/player.css`, `static/js/reproductor.js`, `templates/reproductor.html`, `routes/api_screen.py`, `routes/api_prepared_media.py`, `database/models/prepared_media.py`, `database/services/prepared_media_service.py`, `database/services/game_state_service.py`, `utils/state_files.py`, `utils/rag_indexer.py`, `app.py`, `MANUAL.md`, `CLAUDE.md`, `version.py`, `CHANGELOG.md`

## [2.38] — 2026-12-31 — La música sigue sonando al cambiar de pantalla

### Contexto
La música de la pestaña Audio sonaba en la propia página de la Mesa: al ir a Campaña, al Mapa o a Relaciones, la Mesa se cerraba y la música se cortaba.

### Añadido
- **Reproductor de música:** al darle a ▶ en la pestaña Audio, la música suena en una ventanita propia de O.R.C.O. (`/reproductor`) que **sigue sonando aunque cambies de pantalla**. Él lleva la cola: al acabar una pista pasa a la siguiente, con aleatorio y repetir. Tiene sus propios botones (▶/⏸, ⏭, ⏹, repetir, aleatorio, posición y volumen); para pararla del todo, se cierra su ventana.

### Cambiado
- La pestaña **Audio** de la Mesa controla el reproductor (▶ ⏸ ⏹ ⏭, aleatorio, repetir, volumen, barra de tiempo, listas y filtros) y enseña lo que suena, también al volver a la Mesa desde otra pantalla.
- La primera vez, el navegador puede pedir permiso para las ventanas emergentes de O.R.C.O., o que se pulse «▶ Empezar» en el reproductor.

### Ficheros modificados
- Nuevos: `templates/reproductor.html`, `static/js/reproductor.js`
- `static/js/master.js`, `templates/master.html`, `routes/views.py`, `MANUAL.md`, `version.py`, `CHANGELOG.md`

## [2.37] — 2026-12-30 — Manual de uso nuevo y botón de Ayuda

### Contexto
El `MANUAL.md` era todavía el del antiguo Pantallasistemas, de la primera versión pública: no hablaba de mundos, Campaña, el Mapa, el
diseñador de sistemas, Relaciones ni el móvil, y daba datos que ya no valían.

### Añadido
- **Botón «Ayuda»** en la barra de arriba, en todas las pantallas: abre el manual dentro de O.R.C.O. (también sin internet), con un
  índice para saltar a cada apartado, y la guía de instalación, las novedades de cada versión y la presentación.

### Cambiado
- **`MANUAL.md` reescrito** como el manual de uso de O.R.C.O., un apartado por pantalla: la barra, Mundos, Ajustes del mundo, Mesa
  (iniciativa, paneles, escenario y multimedia, grimorio, tiradas e historial, ficha imprimible), pantalla de jugadores, Campaña, Mapa,
  Relaciones y facciones, Sistema de juego (características, tablas de referencia, campos calculados, biblioteca), fichas y grimorio,
  jugadores en el móvil, vistas para tablet, asistente con IA, uso sin internet y temas.
- **`INSTALAR.md`** se queda para instalar y empezar: lo del uso pasa al manual.
- **`README.md`:** las novedades (Relaciones, sistema de juego, móvil sin internet) y las rutas actuales del grimorio y de las tablas de ejemplo.

### Ficheros modificados
- Nuevos: `routes/ayuda.py`, `templates/ayuda.html`
- `MANUAL.md`, `INSTALAR.md`, `README.md`, `app.py`, `templates/layout/orco_barra.html`, `static/css/orco.css`, `static/js/orco-iconos.js`,
  `version.py`, `CHANGELOG.md`

## [2.36] — 2026-12-30 — Mapa de relaciones con facciones, y una Mesa más cómoda

### Contexto
Ver de un vistazo quién es quién en una campaña: qué siente cada PJ y PNJ por los demás, y a qué bando pertenece cada uno. Todo sale de las notas, así que también se puede escribir a mano en Obsidian. De paso, retoques de la Mesa pedidos al usarla.

### Añadido
- **Mapa de relaciones** (botón **Relaciones** en la barra de arriba y en el Mapa; solo para el máster, no se proyecta): los PJ, PNJ, facciones y otras notas del mundo como hexágonos con su retrato, unidos por sus relaciones. Hay un tablero por campaña.
  - **Poner** a alguien: se pulsa su nombre en la columna izquierda y luego un hexágono libre, o se arrastra. **Mover**: arrastrando. **Relacionar**: «Relacionar con…» y se pulsa al otro.
  - Cada relación es un texto libre con un **tono** opcional (bien, mal, tenso o familia), que da el color de la línea, y una **flecha** hacia aquel a quien se refiere. Son recíprocas: basta con escribirla en una nota. Si las dos notas la tienen, salen dos líneas en paralelo, cada una con su tono y su texto.
  - Las menciones `[[ ]]` del texto salen como línea punteada.
  - Al pulsar a alguien, el panel enseña lo que se sabe de él (historia, trasfondo y el texto de su nota, con su formato) y, debajo, el resumen de su ficha, sus facciones y sus relaciones.
  - En las notas queda así: `relaciones: ["[[Bram]] (amistad, bien)"]` y su sitio en `relaciones_pos`. También se lee el formato de texto `relaciones: "Tobías (lealtad), Mirela (desconfianza)"`.
- **Facciones:** notas con `tipo: facción` (la plantilla «Facción» de Campaña). Se pertenece con `faccion: "[[Hermandad del Puente]]"` en el personaje o con un `[[enlace]]` en «## Miembros» de la facción; un personaje puede ser de varias.
  - En el tablero, un **reborde de color** por facción; la columna izquierda las lista (al pulsar una se resaltan los suyos) y agrupa por facción a los que faltan por poner. La propia facción también se pone y se relaciona.
  - **+ Facción** crea su nota en `Facciones/` con el color que elijas; desde el panel de un personaje se le añade o se le quita una facción.
- **Mesa: paneles laterales plegables y de ancho ajustable.** Iniciativa y Grimorio tienen un botón para plegarlos en una tira estrecha y dar todo el sitio al centro (la pizarra se ensancha); entre cada uno y el centro hay un asa para cambiar el ancho (doble clic: el de serie). Se recuerda en el navegador.

### Cambiado
- **Ficha de la Mesa más pequeña:** la de un PJ o un monstruo sale en una ventana compacta, de la altura de su contenido; el resumen del PJ ya no enseña los campos vacíos y los botones de abajo pasan a dos filas.
- **Retratos:** en la ficha de la Mesa y de la tablet se ven enteros y escalados, en vez de recortados a todo el ancho; y en todos los recortes (turno activo, miniaturas, pantalla de jugadores, tablero de relaciones) se prioriza la parte de arriba, donde suele estar la cara.
- La Mesa ya no enseña la pantalla de presentación con el logo de Pargen al abrirse.

### Ficheros modificados
- Nuevos: `routes/relaciones.py`, `utils/relaciones.py`, `templates/relaciones.html`, `static/js/relaciones.js`, `static/css/relaciones.css`, `static/js/mesa-paneles.js`
- `app.py`, `templates/layout/orco_barra.html`, `static/js/orco-iconos.js`, `modulos/hexmapa/static/index.html`, `modulos/hexmapa/servidor.py`
- `templates/master.html`, `templates/content_detail.html`, `templates/player.html`, `templates/layout/base.html`, `templates/layout/base_tablet.html`, `static/css/master.css`, `static/css/tablet.css`, `static/css/player.css`, `static/css/themes/orco.css`
- `INSTALAR.md`, `version.py`, `CHANGELOG.md`

## [2.35] — 2026-12-29 — Entrar con orco.local, sin IP

### Contexto
Que los jugadores no tengan que teclear una IP como `192.168.1.37`: en la misma Wi-Fi, O.R.C.O. se anuncia con un nombre fácil.

### Añadido
- **`orco.local`:** O.R.C.O. se anuncia en la red local (mDNS, lo mismo que usan las impresoras; sin internet), así que en la misma Wi-Fi se puede entrar con `http://orco.local:5001/view/ficha?elegir=1`. Lo entienden iPhone, iPad, Mac y Windows; muchos Android no, y con ellos lo seguro es el QR.
  - Sale al arrancar, junto a las direcciones, y en la página **Jugadores** («Sin QR, en la misma Wi-Fi…»).
  - Si en la red ya hay otro O.R.C.O. con ese nombre, el segundo usa `orco-2.local`.
  - `ORCO_NOMBRE_LOCAL` en el `.env` cambia el nombre, o lo apaga con «no».
  - Si no se puede anunciar (sin la librería o porque la red no lo permite), todo sigue igual con la IP y los QR.

### Cambiado
- Nueva librería `zeroconf` (y su dependencia `ifaddr`). Tras un `git pull`, `run.sh` y `run.bat` la instalan solos al arrancar.

### Ficheros modificados
- Nuevo: `utils/nombre_local.py`
- `app.py`, `routes/red.py`, `templates/jugadores.html`, `requirements.txt`, `run.sh`, `run.bat`, `.env.ejemplo`, `INSTALAR.md`, `version.py`, `CHANGELOG.md`

## [2.34] — 2026-12-29 — Funciona sin internet y arranca bien en un Mac sin red

### Contexto
O.R.C.O. tiene que valer en una mesa sin internet: un portátil y los móviles de los jugadores con una Wi-Fi local. Al probarlo en un Mac sin conexión, las páginas se quedaban esperando.

### Corregido
- **Sin internet las páginas se quedaban esperando:** todas cargaban sus fuentes de letra de Google, y el navegador esperaba la respuesta antes de pintar la página. Ahora O.R.C.O. lleva dentro sus fuentes (Archivo, Cinzel, IM Fell English, Press Start 2P y el resto; solo los alfabetos latinos, menos de 1 MB) y no pide nada fuera.
- **La pizarra no funcionaba sin internet:** la pantalla de jugadores y la pizarra de la tablet cargaban su librería de dibujo de un servidor externo. Ahora usan la que lleva O.R.C.O., la misma versión que la Mesa.
- **Arranque en un Mac sin red:** O.R.C.O. tardaba mucho en arrancar porque esperaba a que macOS dijera la dirección del propio equipo. Ahora no espera más de un segundo.

### Cambiado
- `run.sh` y `run.bat` ya no abren el navegador a los 2 segundos a ciegas: lo abre O.R.C.O. cuando ya está listo.
- La pantalla de jugadores solo pide la librería de YouTube cuando se proyecta un vídeo o un audio de YouTube (eso sí necesita internet).
- Al arrancar, además de las direcciones para los móviles, avisa de qué hacer con el **cortafuegos** en Mac, Windows o Linux.
- `INSTALAR.md`: cómo **descargar** O.R.C.O. (`git clone` o el `.zip`), cómo **actualizarlo** (`git pull`) y qué necesita internet (solo YouTube y la IA de la API de Claude).

### Añadido
- `static/fonts/` con las fuentes y sus licencias (todas SIL Open Font License 1.1; detalle en `static/fonts/LICENCIAS.md`).

### Ficheros modificados
- Nuevos: `static/css/fuentes.css`, `static/fonts/` (fuentes, `LICENCIAS.md` y `licencias/`)
- `static/css/orco.css`, `static/css/themes/*.css` (10 temas), `templates/select_system.html`, `templates/player.html`, `templates/views/ficha_tablet.html`, `templates/views/whiteboard_tablet.html`, `modulos/hexmapa/static/index.html`, `modulos/hexmapa/servidor.py`
- `static/js/player.js`, `utils/red_local.py`, `app.py`, `run.sh`, `run.bat`, `INSTALAR.md`, `version.py`, `CHANGELOG.md`

## [2.33] — 2026-12-29 — Diseñador de sistemas, fase 4: características, tablas de referencia y campos calculados

### Contexto
Que cada sistema de juego diga sus propias reglas sin tocar el código: cómo se tiran y qué modificador dan las características, las tablas de las que salen los números (GAC0, ajustes, habilidades de ladrón…) y los campos que se calculan solos. Hasta ahora, parte de esto (la ficha imprimible, el GAC0) estaba escrito a mano para AD&D y esperaba nombres de campo fijos.

### Añadido
- **Características** (Sistema → Características): tirada común (`3d6`, `4d6kh3`…), mínimo y máximo, y **modificador** sin, por **fórmula** (`(valor - 10) // 2`), **por tramos** (3 → −3 … 18 → +3) o sacado de una **columna de una tabla de referencia**. Cada característica puede tener su propia tirada. Con una leyenda que explica cómo se escriben las tiradas.
  - Las fichas enseñan el **modificador** junto a cada característica en Campaña, en la Mesa (también en ✏️ Editar, mientras escribes), en el móvil y en la ficha imprimible.
  - **🎲 Tirar características** en Campaña y en la Mesa, con la tirada del sistema (antes, siempre 3d6).
- **Tablas de referencia** (Sistema → Tablas de referencia): las reglas que usa el sistema (GAC0 por nivel, ajustes de cada característica, PG, casillas de arma, idiomas, conjuros por nivel, clases, razas, pericias, habilidades de ladrón, armas…) son **notas Markdown** con una tabla, que se ven y se editan también en Obsidian. Se leen en capas: las **de serie** (de ejemplo, inventadas), las **tuyas** completas fuera del repositorio (`ORCO_TABLAS_PRIVADAS` en el `.env`) y las **de un mundo** (Editar en este mundo / Volver a la original / Nueva tabla). La ficha imprimible, el formulario de creación de PJ y la calculadora de PX leen de ellas.
  - `tools/convertir_tablas_adnd2e.py` pasa las tablas del formato antiguo (`datos_locales/…py`) a notas; el formato antiguo sigue funcionando.
- **Campos calculados:** un tipo de campo nuevo, **Calculado**, con una fórmula: cuentas, otros campos de la ficha (también otros calculados), `min`, `max`, redondeos, condiciones, **`mod(fue)`** y **`tabla("Tabla", buscado, "Columna")`**, que se pueden anidar: `tabla("GAC0 por nivel", nivel, tabla("Clases", clase, "Grupo"))`.
  - Se calculan al abrir la ficha, no se guardan en la nota, y valen igual en Campaña, la Mesa, el móvil y la impresión. Si no se pueden calcular (falta un dato o no está en la tabla), se usa lo que tenga escrito la nota.
  - Las fórmulas son seguras: solo admiten lo de esa lista, y una fórmula con otra cosa no deja guardar el sistema.
  - En el editor, **Probar con las fichas del mundo** enseña qué da en cada ficha y qué le falta, sin guardar.
  - Campaña los enseña en solo lectura y los recalcula al momento; en la Mesa salen en solo lectura y desde el móvil no se pide cambiarlos.
- **Listas que salen de una tabla:** un campo de tipo lista puede tomar sus opciones de la primera columna de una tabla de referencia («Opciones de una tabla»). Para añadir una opción, se añade una fila a la tabla.
- **Ficha del PJ en la Mesa:** pulsar un PJ de la pestaña Jugadores abre su ficha resumida (como los PNJ y monstruos), con las características y su modificador, y los botones **📄 Imprimir** y **✏️ Editar**.
- **Campaña:** **🗑 Borrar** una nota (va a la papelera de la carpeta de trabajo; pregunta y avisa si otras notas la enlazan), **+** para crear campañas desde el panel izquierdo y **📄 Imprimir ficha** en las fichas de PJ.

### Cambiado
- **AD&D 2e:** el **GAC0 del PJ es un campo calculado** a partir de la clase y el nivel. Un multiclase que no está en la tabla conserva el GAC0 escrito en su ficha. La armadura de las habilidades de ladrón saca sus opciones de su tabla.
- **OSR mínimo:** dos campos calculados de ejemplo, **Ataque cuerpo a cuerpo** (`ataque + mod(fue)`) y **Ataque a distancia** (`ataque + mod(des)`).
- **Papeles en todas partes:** la ficha imprimible y la Mesa buscan la vida máxima, la defensa, el ataque, el nivel y los PX por su **papel** en el sistema, no por nombres de campo fijos. La ficha imprimible sale entera con cualquier sistema: atributos de sus características, recuadro de combate por papeles y el resto de campos en sus grupos.
- **Ficha del turno activo:** enseña los datos de combate por papeles y las características con su modificador; el nombre sale siempre, también si no tiene retrato.
- **«+ Nueva» con la plantilla PJ o PNJ** en Campaña crea una ficha del sistema en `PJ/` o `PNJ/` (antes, una nota suelta que la Mesa no veía).
- Al crear un mundo ya no se copian las tablas de serie: solo las que edites en él.

### Corregido
- **Impresión:** en papel la ficha salía descolocada (la página 1 medio vacía y 6 o 7 páginas). Ahora es más compacta y cabe en 3 páginas.
- Con las tablas de ejemplo, la armadura de las habilidades de ladrón no aplicaba ningún ajuste (los nombres de la lista no coincidían con los de la tabla).

### Ficheros modificados
- Nuevos: `systems/caracteristicas.py`, `systems/calculados.py`, `systems/reglas_adnd2e.py`, `utils/formulas.py`, `utils/tablas_referencia.py`, `tools/convertir_tablas_adnd2e.py`, `sistemas/AD&D 2e/Tablas de referencia/` (23 tablas de ejemplo)
- `systems/cargador.py`, `systems/registry.py`, `systems/fichas.py`, `sistemas/AD&D 2e/sistema.yaml`, `sistemas/OSR mínimo/sistema.yaml`
- `routes/views.py`, `routes/api_characters.py`, `routes/api_players.py`, `routes/api_table.py`, `routes/campana.py`, `routes/sistema.py`, `utils/sheet_summary.py`
- `templates/master.html`, `templates/layout/base.html`, `templates/content_detail.html`, `templates/player_sheet.html`, `templates/campana.html`, `templates/views/ficha_tablet.html`
- `static/js/master.js`, `static/js/sistema.js`, `static/js/campana.js`, `static/js/ficha_pixel.js`, `static/js/orco-iconos.js`, `static/css/master.css`, `static/css/sistema.css`, `static/css/campana.css`, `static/css/ficha_pixel.css`
- `.env.ejemplo`, `INSTALAR.md`, `datos_locales/LEEME.md`, `version.py`, `CHANGELOG.md`

## [2.32] — 2026-12-28 — Generadores d30 en la Mesa, viaje y diario de campaña en el Mapa, y generador de calendarios

### Contexto
Traer a la mesa toda la creación aleatoria de las tablas d30 (antes solo estaba el PNJ rápido) y decidir dónde se guarda cada cosa. De paso, que el viaje viva entero en el Mapa, que ya sabe la fecha, el terreno y la zona del grupo, y que todo lo que se genera allí quede apuntado en un diario de la campaña.

### Añadido
- **🎲 Generadores d30 en la Mesa** (bajo la iniciativa): abre el d30 entero (personajes, asentamientos, aventuras y lugares, mazmorras) y la barra de arriba cambia según lo generado:
  - **Lugares** (asentamiento, taberna, tienda, aventura, ruina, templo, culto, lugar mágico, castillo) → **Guardar en Lugares**: una nota en `Lugares/` del mundo, que se ve en Campaña y en Obsidian. Al guardar pregunta si se pone en el mapa, en el hex donde está el grupo: la ficha del hex incrusta la nota y sale el icono.
  - **Gente** (guardias, noble, sabio, peregrinos) y PNJ con clase u oficio → **Guardar como PNJ** en `PNJ/`.
  - **Lo del momento** (trampa, veneno, tesoro, objeto mágico, blasón…) → **Al chat**, como mensaje secreto del máster (queda en el historial de la mesa), o como nota en `Lugares/`.
  - **Encuentro de mazmorra** → además, **A la iniciativa**, con los PG tirados por sus DG.
- **Más viaje en el Mapa** (panel Viaje): **Caza y forrajeo**, **Desvío del rumbo**, **Encuentro de camino** y **Reclutar**, con las tablas del d30 y el clima, el terreno y el mes del grupo.
- **Diario de campaña:** el diario de cada campaña (ahora `Diario de campaña.md`, junto a su `CAMPANA.md`) apunta, bajo una cabecera por fecha del calendario, todo lo que se genera en el Mapa: el clima del día, «Tirar el día», caza, desvío, camino, reclutar, los lugares añadidos a un hex (con enlace a su ficha), el rasgo o la habitación tirados en un hex y las regiones pobladas. Los grupos sin campaña lo apuntan en el diario general del mundo.
- **Generador de calendarios** (Mapa → Viaje → Calendario…): junto a las plantillas, **«O generar uno»** con estilo **Labores y estaciones**, **Cielo y constelaciones**, **Nombres inventados**, **Sagrado y antiguo** o **Mezcla**, y **🎲 Generar**. Cambia nombres y forma: de 8 a 13 meses, semana de 5 a 10 días, de 0 a 3 lunas y a veces dos soles; cada mes con su estación, su mes real para el clima (la siega cae en verano) y su forma de decir la fecha («3 de la Siega», «3 del Cazador»). No se guarda hasta pulsar «Guardar calendario».

### Cambiado
- **El viaje sale de la Mesa:** los Generadores d30 de la Mesa ya no traen «Viaje y naturaleza» (clima, camino, caza, desvío, reclutar), que se tiran en el Mapa con los datos del grupo.
- El antiguo «Diario de viaje.md» de cada campaña pasa a llamarse **«Diario de campaña.md»** la primera vez que se escribe en él, y se actualizan sus enlaces en las notas de la campaña.
- El botón **Diario** del Mapa abre el diario en Campaña (dentro de O.R.C.O.) en vez de en Obsidian, y avisa si aún no hay nada apuntado.
- El interruptor «PNJ rápido (d30)» de Ajustes del mundo pasa a llamarse **«Generadores d30»** y enciende las dos cosas.
- En el chat, los mensajes del máster admiten textos más largos (para lo que llega del d30).

### Ficheros modificados
- `d30/app.js`, `d30/index.html`, `d30/estilo.css`, `static/js/master.js`, `templates/master.html`, `routes/views.py`, `routes/api_table.py`, `static/js/campana.js`, `modulos/hexmapa/servidor.py`, `modulos/hexmapa/mundos.py`, `modulos/hexmapa/static/index.html`, `tools/preparar_ejemplo.py`, `ejemplo/…/El vado de las sales/CAMPANA.md`, `version.py`, `CHANGELOG.md`

## [2.31] — 2026-12-26 — Copia del mundo en .zip e historial de la mesa por mundo

### Contexto
Cierre de los mundos portables: poder llevarse un mundo entero (copia de seguridad o pasárselo a alguien) y que el chat y las tiradas de cada partida se queden en su mundo.

### Añadido
- **Copia del mundo (.zip):** en **Ajustes → Copia del mundo**, «Descargar el mundo» baja la carpeta entera (notas, fichas, mapa, tablas, retratos, historial). Una casilla añade el grimorio del sistema (desmarcada por defecto: puede llevar material con derechos de autor).
- **Importar un mundo (.zip)** en la pantalla de mundos: lo mete en la carpeta de trabajo sin pisar nada (si el nombre existe, le añade «(2)»); si trae grimorio y aún no tienes el de ese sistema, lo instala, y si ya lo tienes, respeta el tuyo. Rechaza `.zip` con rutas peligrosas, enlaces o de más de 1 GB.
- **Historial de la mesa por mundo:** cada tirada y cada mensaje se guarda también en el propio mundo (`Mesa/registro.jsonl`), así que viaja con él. En la Mesa, **🎲 Mesa → 📜 Historial de la mesa** enseña los días de partida y todo lo que pasó (mensajes secretos incluidos), y **💾 Guardar como nota** deja ese día en `Mesa/Sesión AAAA-MM-DD.md`. Lo que había en el registro común de versiones anteriores se reparte una vez entre sus mundos.

### Cambiado
- Por el enlace público de internet, de la mesa solo pasa lo del jugador (chat, tiradas, presencia, su ficha): el historial y la copia del mundo quedan cerrados.

### Ficheros modificados
- `utils/historial_mesa.py` (nuevo), `routes/api_table.py`, `routes/mundos.py`, `modulos/hexmapa/mundos.py`, `modulos/hexmapa/servidor.py`, `utils/publico.py`, `static/js/table_feed.js`, `static/css/ajustes.css`, `templates/ajustes.html`, `templates/mundos.html`, `templates/master.html`, `templates/player.html`, `INSTALAR.md`, `version.py`, `CHANGELOG.md`

## [2.30] — 2026-12-26 — Retratos dentro del mundo, grimorio compartido por sistema y conjuros con plantilla

### Contexto
Último tramo de los mundos portables: que las imágenes viajen con el mundo y que el grimorio (monstruos, conjuros, reglas) deje de vivir dentro del programa y lo compartan todos los mundos del mismo sistema. De paso, lo que faltaba para trabajar con el grimorio desde la Mesa.

### Añadido
- **Retratos dentro del mundo.** Las imágenes de PJ, PNJ y criaturas del mundo se guardan en `Adjuntos/Retratos/<PJ|PNJ|Bestiario>/` del propio mundo, así que al copiarlo o exportarlo van con él. Las que estaban dentro del programa (versiones anteriores) pasan solas al mundo la primera vez que se abre.
- **Grimorio compartido por sistema.** Monstruos, conjuros y reglas viven en la carpeta de trabajo, en `Grimorios/<id del sistema>/` (`Monstruos/`, `Conjuros/`, `Reglas/`, `Retratos/`), y los comparten todos los mundos de ese sistema; las criaturas propias de un mundo siguen en su `Bestiario/`. La primera vez se copia ahí el grimorio que trae O.R.C.O., con sus imágenes. Con `ORCO_GRIMORIOS` en el `.env` se pueden tener en otro sitio (por ejemplo, fuera del vault de Obsidian).
- **+ Nuevo en Conjuros y Reglas** (Mesa): crea la nota en el grimorio con una plantilla y la abre para editarla.
- **Conjuros y reglas con formulario según el sistema:** el sistema define las fichas `conjuro` y `regla` (en AD&D 2e: clase Mago/Clérigo, nivel, escuela y esfera; en OSR mínimo: clase y nivel), editables en el editor de Sistema. Al guardar, el conjuro entra en los filtros de clase y nivel sin recargar.
- **📷 Imagen en conjuros y reglas**, como en los monstruos (se guarda en el grimorio y se puede proyectar).
- **Tablas:** en la pestaña 🎲 Tablas de la Mesa, **+ Nueva tabla** y, al abrir una, **✏️ Editar**, que llevan al editor de Ajustes.

### Corregido
- Un conjuro nuevo con su clase no aparecía en el filtro de esa clase hasta recargar.
- El botón 📷 Imagen no hacía nada en conjuros y reglas.

### Ficheros modificados
- `utils/retratos.py` (nuevo), `utils/grimorio.py` (nuevo), `routes/views.py`, `systems/registry.py`, `modulos/hexmapa/servidor.py`, `modulos/hexmapa/mundos.py`, `sistemas/AD&D 2e/sistema.yaml`, `sistemas/OSR mínimo/sistema.yaml`, `utils/publico.py`, `static/js/master.js`, `templates/master.html`, `templates/ajustes.html`, `templates/generator_detail.html`, `.env.ejemplo`, `INSTALAR.md`, `version.py`, `CHANGELOG.md`

## [2.29] — 2026-12-25 — Editor de Campaña nuevo, personajes a mano y mesa por internet más segura

### Contexto
El editor de notas era Markdown casi en bruto y las propiedades salían duplicadas y sin explicar. Además, una revisión a fondo de lo hecho en los últimos días sacó fallos que podían cambiar notas, y que el enlace público de internet dejaba entrar a todo lo del máster.

### Añadido
- **Editor de Campaña nuevo.** Cada nota enseña su **título** (cambiarlo renombra el fichero y actualiza los `[[enlaces]]` que la apuntan) y sus **propiedades como formulario** (en las fichas de PJ, PNJ y criatura, con los campos de su sistema). Cuatro modos: **Visual** (escribes viendo el resultado, con barra de formato: títulos, negrita, listas, casillas, enlaces a notas, imágenes, avisos, columnas y tablas), **Markdown** (el fichero en bruto, con su cabecera), **Dividido** (Markdown y vista a la vez) y **Leer**.
- **Columnas en las notas**, guardadas como avisos anidados que Obsidian entiende (`> [!columnas]` y un `> > [!col]` por columna); salen en columnas en Leer, Dividido y al proyectar.
- **Aviso de fidelidad:** si una nota tiene algo que el modo Visual no conserva tal cual (alineación de tablas, HTML…), lo dice y ofrece editarla en Markdown.
- **Personajes en Campaña:** arriba del panel izquierdo, los PJ y PNJ del mundo, con **+** para crear uno ya como ficha de su sistema. Son los mismos ficheros que ve la Mesa.
- **Duplicar** una nota (en su carpeta, con otro nombre).
- Panel derecho de **relaciones**: quién enlaza aquí, a qué enlaza la nota (y las notas que aún no existen) y sus etiquetas.

### Cambiado
- **El enlace público de internet («Abrir la mesa a internet») solo deja entrar a lo de los jugadores:** su ficha, la iniciativa (sus PG y su estrés), el turno, el chat, las tiradas, las peticiones y la pantalla de jugadores. La Mesa, Campaña, Mapa, Ajustes, Mundos y la API del máster quedan cerrados. Desde casa o por Tailscale, todo igual.
- **El móvil del jugador se identifica con la ficha de su PJ**, no con la iniciativa: elegir personaje ya no lo mete en la iniciativa, fuera de ella ve su ficha, tira y chatea con su nombre (y puede **entrar en la iniciativa** con un botón), y si el máster lo quita de la iniciativa no vuelve a «¿Quién eres?».
- **Sin categorías de PNJ:** el PNJ rápido es el de las tablas d30, y ya no se crean solas categorías ni equipo en los mundos.
- El árbol de Campaña enseña también las carpetas vacías y deja `Sistema/` al final como configuración.
- Las notas nuevas ya no repiten el título como `# Nombre`.

### Corregido
- El modo Visual quitaba el `!` de las notas incrustadas `![[nota]]`, perdía el tamaño de `![[imagen.png|300]]` y el pliegue de `> [!info]-`, y añadía barras invertidas (`\*`, notas al pie) y `&lt;`.
- El formulario de propiedades dejaba editar como texto las listas de objetos (y las estropeaba) y quitaba propiedades sin preguntar.
- Renombrar una categoría con el nombre de otra la sobrescribía; renombrar una nota con otra del mismo nombre en otra carpeta habría cambiado también sus enlaces.
- Las tablas de encuentros d100 con filas como «96-00» no encontraban la fila.

### Ficheros modificados
- `frontend/visual.js` (nuevo), `frontend/editor.js`, `frontend/package.json`, `frontend/package-lock.json`, `static/vendor/orco-editor.js`, `templates/campana.html`, `static/js/campana.js`, `static/css/campana.css`, `routes/campana.py`, `utils/publico.py` (nuevo), `app.py`, `routes/api_table.py`, `static/js/ficha_pixel.js`, `static/css/ficha_pixel.css`, `templates/views/ficha_tablet.html`, `database/services/pnj_categoria_service.py`, `routes/api_pnj_categorias.py`, `utils/mundo_datos.py`, `routes/orco.py`, `templates/generator_detail.html`, `templates/player.html`, `static/css/player.css`, `static/css/themes/orco-base.css`, `static/css/themes/orco.css`, `static/css/themes/player_orco.css`, `INSTALAR.md`, `version.py`, `CHANGELOG.md`

## [2.28] — 2026-12-25 — Ajustes del mundo, herramientas de la Mesa y encuentros OSR

### Contexto
Cada mundo necesitaba un sitio propio para todo lo suyo, y poder decidir qué herramientas usa: hasta ahora la antorcha salía o no según la iniciativa del sistema, y el generador de encuentros (heredado de D&D 5e) no aparecía nunca.

### Añadido
- **Página «Ajustes del mundo».** Reúne en una sola página todo lo del mundo, con un índice a la izquierda: **General** (nombre, descripción y género), **Sistema de juego** (abrir su editor o la biblioteca), **Herramientas de la Mesa**, **Campañas**, **Tablas aleatorias** (con su editor y ✨ Proponer entradas), **Encuentros**, **Archivos** y **Borrar mundo**. Se llega con el botón **Ajustes** de cada mundo en la pantalla de mundos, o con **⚙ Ajustes** en la barra de arriba cuando ya estás dentro.
- **Herramientas de la Mesa con interruptor, por mundo:** antorcha (también la llama de la pantalla de jugadores), encuentros, tablas aleatorias, equipo, PNJ rápido (d30) y calculadora de PX. La Mesa solo enseña lo encendido. Se guardan en la cabecera de `MUNDO.md` (solo lo que cambies); un sistema puede sugerir valores por defecto con una clave `herramientas:` en su `sistema.yaml`.
- **Encuentros en clave OSR** (Mesa → ⚔️ Encuentro): eliges una tabla de `Encuentros/` del mundo y al tirar sale la criatura, cuántos aparecen, su ficha del bestiario (DG, CA, GAC0, ataques, moral, PX), la reacción, la distancia y la sorpresa (reglas de AD&D 2e si el sistema es de esa familia; si no, de B/X). **A la iniciativa** añade el grupo con sus PG tirados.
- El género del mundo es el que proponen por defecto las tablas aleatorias.

### Cambiado
- La pantalla de mundos queda para elegir y crear mundos y para la carpeta de trabajo: cada mundo tiene **Entrar**, **Mapa** y **Ajustes**; campañas, tablas, archivos y borrar están ahora en Ajustes.
- **«Sistema» sale de la barra de arriba:** se abre desde Ajustes, y el editor tiene un enlace para volver.
- La **calculadora de PX** ya no es solo de AD&D 2e: sirve en cualquier sistema que tenga un campo de PX en la ficha de criatura y en la de PJ (el bono del +10 % sigue siendo de AD&D).
- La antorcha ya no depende de que la iniciativa sea ascendente.

### Quitado
- El generador de encuentros de D&D 5e (presupuesto de PX por dificultad y valor de desafío), que no aparecía en ningún sistema.

### Ficheros modificados
- `templates/ajustes.html` (nuevo), `static/css/ajustes.css` (nuevo), `routes/mundos.py`, `routes/orco.py`, `routes/api_encounter.py` (borrado), `modulos/hexmapa/mundos.py`, `modulos/hexmapa/servidor.py`, `systems/cargador.py`, `app.py`, `templates/mundos.html`, `templates/master.html`, `templates/player.html`, `templates/sistema.html`, `templates/layout/orco_barra.html`, `static/js/orco-iconos.js`, `INSTALAR.md`, `version.py`, `CHANGELOG.md`

## [2.27] — 2026-12-25 — Tablas aleatorias propias de cada mundo, con generador

### Contexto
Tercer paso de los mundos portables: lo que vivía en la base de datos del programa (tablas aleatorias, equipo y categorías del PNJ rápido) pasa a ser parte del mundo, como notas Markdown que viajan con su carpeta. Y cada mundo, sea del género que sea, puede tener sus propias tablas.

### Añadido
- **Botón «Tablas» en cada mundo** (pantalla de mundos): lista sus tablas y permite crearlas, editarlas y borrarlas. Cada tabla tiene nombre, dado (d4 a d100), tipo y género; las entradas se escriben una por línea y un contador avisa si sobran o faltan para el dado. Al editar, las entradas que ya estaban conservan su marca de «usada». Borrar manda la nota a la papelera de la carpeta de trabajo.
- **✨ Proponer entradas:** rellena un borrador para el dado elegido según el tipo (rumores, ganchos de aventura, encuentros, detalles de lugar, PNJ, objetos curiosos o libre) y el género (fantasía, contemporáneo, ciencia ficción, terror, postapocalíptico), combinando plantillas con piezas propias de cada género. Funciona sin internet. Si tienes instalada la IA, aparece la opción «con IA» con un tema opcional.
- **Pestaña «🎲 Tablas» en la Mesa** con las tablas del mundo activo: se abren y se tiran como los generadores del grimorio (tirar, marcar usadas, reiniciar), sin necesitar una regla.
- El botón «Archivos» explica las carpetas nuevas, y `INSTALAR.md` cuenta cómo son las tablas.

### Cambiado
- **Las tablas aleatorias viven en `Tablas/` del mundo**, una nota por tabla. Cada entrada es una línea `- [ ] texto ^t3`: `[x]` marca las ya usadas en mesa y el `^t3` es su identificador (las líneas que escribas a mano lo reciben solas). La primera vez que se abre una regla «Generador» del grimorio, su tabla se copia al mundo.
- **El equipo** pasa a `Sistema/Equipo.md` (una tabla Markdown) y **las categorías del PNJ rápido** a `Sistema/Categorías de PNJ/`, una nota por categoría con sus características por DG y su equipo por nivel. Renombrar o borrar un objeto lo cambia también en las categorías. Un mundo sin categorías recibe las de ejemplo.
- **Si vienes de una versión anterior**, lo que tuvieras en la base de datos (tablas, equipo y categorías) pasa una sola vez al primer mundo que abras.

### Ficheros modificados
- `utils/mundo_datos.py` (nuevo), `utils/generador_tablas.py` (nuevo), `database/services/generator_service.py`, `database/services/equipo_service.py`, `database/services/pnj_categoria_service.py`, `database/seed.py`, `routes/mundos.py`, `routes/views.py`, `routes/api_generators.py`, `routes/api_equipo.py`, `routes/api_pnj_categorias.py`, `modulos/hexmapa/mundos.py`, `modulos/hexmapa/servidor.py`, `templates/mundos.html`, `templates/master.html`, `templates/generator_detail.html`, `static/js/master.js`, `static/js/tablet_pnjs.js`, `INSTALAR.md`, `version.py`, `CHANGELOG.md`

## [2.26] — 2026-12-22 — Elegir la carpeta de trabajo

### Contexto
Segundo paso de los mundos portables: poder decidir desde O.R.C.O. en qué carpeta viven tus mundos, sin tocar el `.env`, y tenerla a mano para abrirla con otro programa o pasársela a alguien.

### Añadido
- **Elegir la carpeta de trabajo** (la carpeta de la que cuelgan todos tus mundos) desde la pantalla de mundos: **Cambiar…** abre un explorador de carpetas del ordenador donde está instalado O.R.C.O., marca qué carpetas son mundos o contienen mundos, y permite crear una **Carpeta nueva**. La elegida **se recuerda entre arranques**; `ORCO_CAMPANAS` del `.env` queda solo como carpeta inicial.
- **Copiar ruta**, de la carpeta de trabajo y de cada mundo, para abrirla con tu editor de Markdown (también Obsidian) o para pasársela a alguien.
- **Abrir en el explorador**, cuando O.R.C.O. se usa en el propio ordenador.
- Elegir y crear carpetas solo funciona desde tu red local o Tailscale, nunca entrando por el enlace público de internet.
- `INSTALAR.md` explica la carpeta de trabajo.

### Ficheros modificados
- `utils/carpeta_trabajo.py` (nuevo), `config.py`, `routes/mundos.py`, `templates/mundos.html`, `modulos/hexmapa/servidor.py`, `INSTALAR.md`, `version.py`, `CHANGELOG.md`

## [2.25] — 2026-12-21 — Estructura del mundo: marca, avisos, explorador y borrado

### Contexto
Primer paso de la carpeta de trabajo y los mundos portables: que un mundo sea una carpeta clara, que se pueda ver por dentro y que se pueda quitar con seguridad.

### Añadido
- **`MUNDO.md` es la marca del mundo.** Una carpeta con `MUNDO.md` es un mundo aunque no tenga mapa: **el mapa es opcional** (el mundo sale «sin mapa» en la pantalla de mundos, sin botón Mapa, y el Mapa avisa de que no lo tiene). Las carpetas con mapa y sin `MUNDO.md` se siguen reconociendo.
- **Avisos de carpetas incompletas.** Una carpeta con varias subcarpetas de mundo (Bestiario, PJ, PNJ, Campañas, Mapas, Encuentros, Sistema) pero sin `MUNDO.md` sale en la pantalla de mundos con un botón **Convertir en mundo**.
- **Botón «Archivos»** en cada mundo: explora su carpeta (solo lectura) con una explicación de cada carpeta y fichero, y permite leer los ficheros de texto. Dice si una nota es ficha o no.
- **Botón «Borrar»** en cada mundo: avisa de lo que se quita (ficheros, fichas, campañas, mapa, campañas fuera de su carpeta, si es el mundo activo) y pide escribir el nombre. La carpeta no se destruye: pasa a `.trash` dentro de la carpeta de trabajo, de donde se recupera copiándola de vuelta. Ni explorar ni borrar funcionan entrando por el enlace público de internet.
- `INSTALAR.md` explica la estructura de un mundo, los avisos, el explorador y el borrado.

### Corregido
- Una nota cualquiera en `Bestiario/`, `PJ/` o `PNJ/` contaba como ficha (y salía como criatura). Ahora solo es ficha un `.md` con cabecera (`---`) con datos propios (`nombre`, `dg`, `ca`…); sin cabecera o con solo etiquetas se ignora.

### Ficheros modificados
- `modulos/hexmapa/mundos.py`, `modulos/hexmapa/servidor.py`, `routes/mundos.py`, `systems/fichas.py`, `templates/mundos.html`, `INSTALAR.md`, `version.py`, `CHANGELOG.md`

## [2.24] — 2026-12-21 — La misma barra en todas las pantallas y abrir la mesa a internet

### Contexto
Pruebas desde una tablet y desde móviles sin Tailscale: no se encontraban los botones de cada parte y hacía falta una forma sencilla de dejar entrar a jugadores desde fuera de casa.

### Añadido
- **Abrir la mesa a internet desde «Jugadores».** Un panel con **Abrir a internet / Cerrar** (con cierre automático a las 2 h, a las 6 h o a mano) usa Tailscale Funnel para dar un enlace `https` al que puede entrar cualquiera con su móvil, **sin instalar Tailscale**. Con el túnel abierto, ese enlace sale como tercera opción de los códigos QR («Internet · sin Tailscale»). Solo se puede abrir o cerrar desde la Wi-Fi de casa o desde Tailscale, nunca desde el propio enlace público. Si no hay Tailscale o el puerto está ocupado, el panel lo dice y todo lo demás sigue igual. Aviso: el enlace público no tiene contraseña; ábrelo solo mientras juegas. El puerto se puede cambiar con `ORCO_FUNNEL_PUERTO` (por defecto 8443).
- Icono del mundo en la barra común.

### Cambiado
- **La misma barra arriba en todas las pantallas:** Mesa, Campaña, Mapa, Pantalla, Sistema, Jugadores y el mundo activo (que lleva a Mundos), siempre en ese orden y con los mismos iconos. El selector de tema (claro, oscuro, automático, tomo antiguo) está también ahí.
- **Mesa:** desaparece su menú propio y los enlaces repetidos. La cabecera y los tres paneles se reparten la altura de la pantalla en vez de desbordarse.
- **Mapa:** antes no tenía ningún enlace para salir; ahora lleva la barra y sus herramientas quedan debajo. La pantalla de jugadores del mapa no la lleva.
- En pantallas de menos de 1100 px la barra muestra solo los iconos (la página actual conserva su nombre).

### Corregido
- **Tablet:** el panel derecho de la Mesa (bestiario, conjuros, reglas…) no se deslizaba con el dedo porque la lista se aplastaba a unos 70 px. Ahora el panel y la lista se mueven.

### Ficheros modificados
- `routes/red.py`, `utils/red_local.py`, `routes/mapa.py`, `modulos/hexmapa/static/index.html`, `templates/jugadores.html`, `templates/mundos.html`, `templates/master.html`, `templates/campana.html`, `templates/sistema.html`, `templates/layout/orco_barra.html`, `static/css/orco.css`, `static/css/master.css`, `static/js/orco-iconos.js`, `version.py`, `CHANGELOG.md`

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
