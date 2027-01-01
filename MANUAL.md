# Manual de uso de O.R.C.O.

O.R.C.O. (Organizador Rolero de Campañas OSR) es una herramienta para preparar y dirigir campañas OSR desde el navegador.
Este manual explica cada pantalla. Para instalarlo y arrancarlo por primera vez, mira [`INSTALAR.md`](INSTALAR.md).

**Contenido:** [La barra](#la-barra) · [Mundos](#mundos) · [Ajustes del mundo](#ajustes-del-mundo) · [Mesa](#mesa) ·
[Pantalla de jugadores](#pantalla-de-jugadores) · [Campaña](#campaña) · [Mapa](#mapa) · [Relaciones y facciones](#relaciones-y-facciones) ·
[Sistema de juego](#sistema-de-juego) · [Fichas, grimorio y retratos](#fichas-grimorio-y-retratos) ·
[Jugadores en el móvil](#jugadores-en-el-móvil) · [Vistas para tablet](#vistas-para-tablet) · [Asistente con IA](#asistente-con-ia-opcional) ·
[Sin internet](#sin-internet) · [Temas](#temas)

Todo lo que guarda O.R.C.O. son **carpetas y ficheros Markdown normales**: se pueden abrir y editar también con Obsidian o cualquier
editor de texto, copiar, compartir o guardar en una copia de seguridad.

---

## La barra

Arriba, en todas las pantallas:

| Botón | Qué abre |
|---|---|
| **O.R.C.O.** | La Mesa |
| **Mesa** | Iniciativa, escenario, grimorio y pizarra: lo de dirigir la partida |
| **Campaña** | Las notas del mundo: sesiones, PNJ, lugares, facciones… |
| **Mapa** | El mapa de hexágonos, los grupos y el viaje |
| **Relaciones** | El mapa de relaciones entre personajes y facciones (solo para el máster) |
| **Pantalla** | La pantalla de los jugadores, en otra ventana (para la tele o un segundo monitor) |
| **Jugadores** | Los códigos QR para que los jugadores entren desde el móvil |
| **Ajustes** | Los ajustes del mundo activo |
| **🌍 (nombre del mundo)** | La pantalla de mundos, para cambiar de mundo o crear otro |
| **Ayuda** | Este manual, la guía de instalación y las novedades de cada versión |

A la derecha, **Tema**: claro, oscuro, automático o tomo antiguo.

---

## Mundos

Un **mundo** es una carpeta con todo lo de un escenario de campaña: su sistema de juego, su mapa, sus fichas, sus tablas y sus campañas.
Todos los mundos viven dentro de tu **carpeta de trabajo**.

En la **pantalla de mundos** (tras la intro, o pulsando el nombre del mundo en la barra):

- **Entrar** abre la Mesa con ese mundo; **Mapa** abre directamente su mapa; **Ajustes**, sus ajustes.
- **＋ Nuevo mundo:** nombre, descripción, sistema de juego (de la biblioteca o **Diseñar uno nuevo** a partir de una base) y, si quieres,
  un primer mapa en blanco con su tamaño, escala y terreno.
- **Importar un mundo (.zip):** mete en tu carpeta de trabajo un mundo que te hayan pasado, sin pisar nada (si el nombre existe, le añade
  «(2)»). Si trae el grimorio de su sistema y tú aún no lo tienes, lo instala.
- **Carpeta de trabajo**, arriba: **Cambiar…** elige otra carpeta del ordenador (con **Carpeta nueva** para estrenar una), **Copiar ruta**
  te da su ruta para abrirla con otro programa y **Abrir en el explorador** la abre (si usas O.R.C.O. en el mismo ordenador).
- **Sistemas de juego:** la biblioteca de sistemas (ver [Sistema de juego](#sistema-de-juego)).

### Qué hay dentro de un mundo

```
Mi mundo/
  MUNDO.md             la marca del mundo: nombre, sistema, descripción, género y herramientas de la Mesa
  Sistema/             su copia del sistema de juego (sistema.yaml), sus tablas de referencia, el equipo y las categorías de PNJ
  PJ/ PNJ/ Bestiario/  una ficha .md por personaje jugador, no jugador o criatura
  Campañas/            una carpeta por campaña, con su CAMPANA.md
  Facciones/           las notas de facción
  Tablas/              tablas aleatorias (rumores, ganchos…): una nota por tabla
  Encuentros/          tablas de encuentros por terreno
  Mapas/               el mapa (<nombre>-hex.json, opcional) y las fichas de los hexes (Fichas/)
  Calendario.json      el calendario del mundo
  Adjuntos/Retratos/   los retratos de PJ, PNJ y criaturas
  Mesa/                el historial del chat y las tiradas, y las sesiones guardadas como nota
```

- El **mapa es opcional**: un mundo sin mapa sirve igual para fichas, campañas y notas.
- Una carpeta que tiene varias de esas subcarpetas pero no tiene `MUNDO.md` sale con un aviso y el botón **Convertir en mundo**.
- Una nota de `PJ/`, `PNJ/` o `Bestiario/` solo cuenta como ficha si su cabecera tiene datos propios (`nombre`, `ca`…).
- Para traer un mundo tuyo, basta con copiar su carpeta dentro de la carpeta de trabajo.

### Campañas

Una **campaña** es una carpeta con un `CAMPANA.md`. Es de un mundo si está dentro de su carpeta o si su cabecera dice `mundo: Nombre`.
Varias campañas pueden compartir mundo: cada una tiene su **grupo en el mapa**, su **fecha** y su **diario de campaña**.
Si la carpeta tiene además `SESION_ACTUAL.md`, `SESION_SIGUIENTE.md`, `PJS.md` o `PNJS.md`, salen como accesos directos en Campaña.

---

## Ajustes del mundo

**Ajustes** en la barra (o en la tarjeta del mundo) reúne todo lo del mundo:

- **General:** nombre, descripción y **género** (el que proponen las tablas: fantasía, contemporáneo, ciencia ficción, terror, postapocalíptico).
- **Sistema de juego:** abre su editor.
- **Herramientas de la Mesa:** antorcha, encuentros, tablas aleatorias, equipo, generadores d30 y calculadora de PX. Se encienden y
  se apagan al marcarlas.
- **Campañas:** las campañas del mundo, con sus grupos y su fecha, y crear otras.
- **Tablas aleatorias:** crear, editar y borrar tablas (rumores, ganchos, encuentros, lugares, PNJ, objetos o libres, con el dado que
  quieras). **✨ Proponer entradas** rellena un borrador según el tipo y el género, o con IA si la tienes. Cada tabla es una nota de
  `Tablas/`, con una entrada por línea: `- [ ] texto ^t3` (la `[x]` marca las ya usadas en mesa y `^t3` es su identificador: no lo borres;
  las líneas nuevas que escribas a mano lo reciben solas).
- **Encuentros:** las tablas de encuentros por terreno.
- **Archivos:** la carpeta del mundo, con una explicación de cada cosa; los ficheros de texto se pueden leer.
- **Copia del mundo:** **Descargar el mundo** en un `.zip` (copia de seguridad o para pasárselo a alguien). La casilla del grimorio lo
  incluye, pero no la marques si vas a compartirlo: puede llevar material con derechos de autor.
- **Borrar mundo:** pide escribir su nombre; la carpeta no se destruye, pasa a `.trash` dentro de la carpeta de trabajo.

---

## Mesa

La pantalla para dirigir la partida. Tiene tres paneles: **Iniciativa** a la izquierda, **Escenario y multimedia** en el centro y el
**Grimorio** a la derecha.

**Paneles:** el botón rojo **‹ / ›** de arriba de la Iniciativa y del Grimorio los pliega en una tira estrecha, y el centro (con la
pizarra) se ensancha; pulsando la tira se despliegan. Entre cada panel lateral y el central hay un **asa** que se arrastra para cambiar
el ancho (doble clic: el ancho de serie). Se recuerda en el navegador.

**Cabecera:** el turno y la ronda; la **🔥 antorcha** (una cuenta atrás en minutos para la luz, con pausa y ±5 minutos); **📚 Biblioteca** (si tienes la biblioteca de PDF); **📱 Views** (las vistas para tablet);
**🔍 Presbicia** (letra más grande); **📊 GAC0** (en AD&D, la tabla de GAC0); y **Pantallas**, **Cargar** y **Guardar**, que guardan con un
nombre las fichas que tengas fijadas, con su posición, para recuperarlas otro día.

### Iniciativa

- Añade combatientes con nombre e iniciativa, o desde el grimorio (**+ Añadir** en la ficha de un monstruo, con sus PG tirados) y
  desde Jugadores (**⚔️ Iniciativa** en la tarjeta de un PJ).
- **Siguiente ▶** y **⏪** pasan el turno; **📺 Ver** pone la iniciativa en la pantalla de jugadores; **Reset** la vacía. Los monstruos con 0 PV o menos siguen en la lista, pero su turno se salta (los PJ, nunca).
- En cada combatiente se cambian la iniciativa y los PG; ✕ lo quita. Pulsar su nombre abre su ficha.
- **Retratos en vídeo:** en las listas y en la ficha del turno se ve su primer fotograma, quieto. En la pantalla de iniciativa, el
  retrato grande se reproduce **una vez** cuando le llega el turno.
- Arriba del grimorio sale la **ficha del turno activo**: retrato, nombre, datos de combate (vida, defensa, ataque, nivel, PX) y
  características con su modificador.
- **🏆 Calculadora de PX:** suma los PX de los monstruos derrotados y los extra (interpretación, objetivos…), los reparte entre los
  jugadores y los apunta en sus fichas con **Aplicar a los jugadores**.
- **🎲 Generadores d30:** asentamientos, tabernas, tiendas, ruinas, templos, gente, trampas, tesoros, encuentros de mazmorra… La barra de
  arriba cambia según lo generado: **Guardar en Lugares** (una nota en `Lugares/`, y si quieres, en el hex del grupo del mapa),
  **Guardar como PNJ**, **Al chat** (mensaje secreto del máster) o **A la iniciativa**.

### Escenario y multimedia

El panel central tiene tres pestañas: **Pizarra** (dibujar mapas o esquemas de combate, que se ven en la pantalla de jugadores),
**Campañas** (leer y proyectar notas de tus campañas) y **🎬 Escenario**, donde se monta lo que ven y oyen los jugadores:

- **Escenas** (arriba): una escena junta lo que hay en la tele, la música y la antorcha. Monta la escena a mano y pulsa
  **+ Guardar lo de ahora**; luego, un clic en la escena lo pone todo a la vez (por ejemplo, «Taberna del Vado» o «Emboscada en el
  bosque», preparadas en casa). La × la borra. Se guardan por mundo.
- **Tele · lo que ven:**
  - **En la tele ahora** enseña lo que está viendo la pantalla de jugadores; **Negro** la pone en negro y **Quitar** la vacía.
  - **Pega un enlace o suelta un fichero**: reconoce si es una imagen, un vídeo, un vídeo de YouTube o una página web y abre una ficha
    con su vista previa, **nombre** y **descripción**, para **Proyectar** ya o **Guardar en la biblioteca** y usarlo más adelante.
    **Subir…** sube un fichero de este ordenador; si es un audio, va como pista de música.
  - **📂 Explorar**: recorre por carpetas las imágenes y vídeos que ya tienes, los de la carpeta del **Mundo** (retratos, mapas,
    adjuntos…) y lo **Subido** antes; al elegir uno se abre la misma ficha para proyectarlo o guardarlo con nombre.
  - Los **vídeos se reproducen una vez** y se quedan en el último fotograma; con un vídeo o un YouTube en la tele, **↻ Volver a
    reproducir** lo pone otra vez desde el principio (también al pulsarlo de nuevo en la biblioteca).
  - **La biblioteca**: todo lo proyectable, con su miniatura; un clic lo pone en la tele (la que está puesta sale marcada en rojo).
    Siempre están **Iniciativa**, **Mapa de hexes** (con la niebla; sigue al grupo, o al que escribas en «grupo») y **Pizarra**.
    **Sonido en la tele:** los navegadores no dejan que una página suene hasta que alguien la toca. Al abrir la pantalla de
    jugadores, toca o haz clic una vez en «Toca para iniciar la sesión». Si no se hizo, los vídeos y YouTube arrancan igual pero en
    silencio, con el aviso «Toca la pantalla para activar el sonido»; un toque y suenan.
    Se filtra por tipo y se busca por nombre o descripción; al pasar por encima, ✏ cambia su nombre y descripción y ✕ lo quita de la biblioteca (el fichero no se borra). YouTube necesita internet.
- **Sonido · lo que oyen:**
  - El **reproductor**: lo que suena, ▶ ⏸ ⏭ ⏹, repetir, aleatorio, volumen y la barra de tiempo. La música suena en una ventanita propia,
    el **Reproductor**, que **sigue sonando aunque cambies de pantalla** (Campaña, Mapa…) y pasa sola a la siguiente pista. La primera vez,
    el navegador puede pedir permitir ventanas emergentes de O.R.C.O., o pulsar «▶ Empezar» en el reproductor. Para pararla del todo,
    cierra su ventana.
  - **Ambientes**: Combate, Exploración, Tensión, Ciudad, Mazmorra, Descanso y Ambiente, con cuántas pistas tiene cada uno. Un toque
    pone una pista de ese ambiente, y al cambiar de música la que sonaba baja y la nueva sube (fundido).
  - **Efectos**: las pistas etiquetadas como «Efectos» salen como botones y suenan **encima** de la música, sin cortarla.
  - **Pistas, etiquetas y listas** (plegado): todas las pistas, con filtros, la etiqueta 🏷 de cada una (de ahí salen ambientes y efectos),
    las listas guardadas y **+ Pista** para subir música.
  - **YouTube (solo audio)** (plegado): guarda vídeos de YouTube con un nombre para oír solo su sonido, sin tapar lo que se ve.

### Grimorio

Pestañas (los nombres dependen del sistema): **Bestiario**, **Conjuros**, **Reglas**, **⚔️ Encuentro**, **👥 Jugadores**,
**📖 Campañas**, **🎒 Equipo** y **🎲 Tablas**.

- **Bestiario, Conjuros y Reglas:** buscar y abrir fichas. **+ Nueva** / **+ Nuevo** crea una con el formulario del sistema.
- **La ficha** de un monstruo o de un PJ sale en una **ventana compacta**, con el retrato entero. Sus botones: **📌 Fijar** (la deja
  flotando mientras juegas), **✏️ Editar**, **🗑️ Borrar**, **📷 Imagen** (pegar o recortar un retrato), **+ Añadir** (a la iniciativa,
  con su iniciativa) y **🖼️ Proyectar imagen**.
- **⚔️ Encuentro:** elige una tabla de `Encuentros/` y **Tirar encuentro**: qué sale, cuántos, su ficha (DG, CA, GAC0, ataques, moral,
  PX), la reacción, la distancia y la sorpresa (reglas de AD&D 2e o, si el sistema es otro, de B/X). **A la iniciativa** los mete con sus PG.
- **👥 Jugadores:** las tarjetas de los PJ (pulsar una abre su ficha resumida) con **⚔️ Iniciativa**, **📄 Imprimir**, **✏️ Editar**
  y 🗑. **+ Nuevo** crea un PJ. En **✏️ Editar**, cada característica enseña su modificador y **🎲** las tira con la tirada del sistema;
  los campos calculados salen en solo lectura. La subpestaña **PNJ** tiene los PNJ del mundo y **🎲 PNJ rápido (d30)**.
- **🎲 Tablas:** tirar las tablas aleatorias del mundo; marca las entradas ya usadas y se reinician.
- **🎒 Equipo:** el catálogo de objetos del mundo.

### Tiradas, chat e historial

Abajo a la derecha, **🎲 Mesa** abre el chat compartido con los jugadores: tiradas (de todos), mensajes y mensajes secretos del máster.
**📜 Historial de la mesa** enseña lo que pasó cada día de partida (secretos incluidos) y **💾 Guardar como nota** lo deja en
`Mesa/Sesión AAAA-MM-DD.md`.

### Ficha imprimible

**📄 Imprimir** (en la tarjeta del PJ, en su ficha o en Campaña) abre la ficha completa lista para imprimir en A4: atributos con su
modificador, combate, armas, equipo, conjuros… Se monta con el sistema del mundo, así que cualquier sistema se imprime entero.

---

## Pantalla de jugadores

**Pantalla** en la barra la abre en otra ventana: llévala a la tele o al segundo monitor y ponla a pantalla completa. Enseña lo que
mandas desde la Mesa (imágenes, vídeos, la iniciativa, la pizarra, tarjetas), el mapa con su niebla y las notas que proyectes desde Campaña.

---

## Campaña

Las notas del mundo activo, en Markdown, compatibles con Obsidian.

- **Izquierda:** buscador, accesos directos de la campaña, **Personajes** (los PJ y PNJ del mundo; **+** crea uno como ficha de su
  sistema), **Campañas** (**+** crea una) y el árbol de carpetas.
- **Centro:** la nota. Arriba, su **título** (cambiarlo actualiza los `[[enlaces]]` que la apuntan) y sus **propiedades** como
  formulario; si es una ficha, con los campos de su sistema, el modificador de cada característica, **🎲 Tirar características**,
  los **campos calculados** (en solo lectura) y **📄 Imprimir ficha**.
- **Modos:** **Visual** (escribir viendo el resultado, con barra para títulos, listas, casillas, enlaces, imágenes, avisos, columnas
  y tablas; escribir `[[Nota]]` enlaza), **Markdown** (el fichero en bruto), **Dividido** y **Leer**. Las columnas se guardan como avisos
  anidados que Obsidian entiende (`> [!columnas]` y un `> > [!col]` por columna). El modo Visual guarda en Markdown estándar y puede
  retocar detalles de formato (marcas de lista, espacios) de las notas que edites con él.
- **+ Nueva** con plantillas (sesión, PNJ, PJ, lugar, facción…). Con la plantilla PJ o PNJ crea una ficha del sistema en su carpeta.
- **Duplicar**, **🗑 Borrar** (pregunta antes, avisa si otras notas la enlazan y la manda a la papelera `.trash`) y **Proyectar** (a la
  pantalla de jugadores).
- **Derecha:** quién enlaza a esta nota, a qué enlaza y sus etiquetas.
- Si la nota cambia por fuera mientras la editas (Obsidian u otro aparato), avisa antes de guardar encima.

---

## Mapa

Mapas de hexágonos con regiones anidadas: un hex del continente puede abrirse en su región, con sus propios hexes, y así hacia dentro.

- **Herramientas** (con su tecla): **M** mover, **T** terreno, **N** niebla, **I** iconos, **R** ríos y caminos, **E** explorado,
  **B** fronteras, **D** medir. **F** encuadra todo, **Intro** entra en el hex elegido, **Retroceso** o **Esc** sube un nivel,
  **Ctrl+Z** deshace, la barra espaciadora pulsada mueve el mapa.
- **Menú del hex** (clic derecho): abrir su ficha (en Campaña o en Obsidian), añadir un lugar del d30, tirar rasgo y habitación (d30),
  poblar toda la región, cambiar el rótulo, crear o borrar mapas y regiones.
- **Fichas de hex:** cada hex puede tener su nota en `Mapas/Fichas/`.
- **Capas:** **Descritos** (los hexes con ficha) y **Explorados**; **Alrededores** en una región.
- **Viaje:** el grupo de cada campaña, su velocidad, la fecha y el clima. **Clima del día**, **Día siguiente**, **Tirar el día**
  (encuentros y sucesos; si sale un encuentro, **→ Mesa** lo mete en la iniciativa), **Caza y forrajeo**, **Desvío del rumbo**,
  **Encuentro de camino** y **Reclutar**. Todo queda apuntado en el **Diario** de la campaña, bajo la fecha del calendario.
- **Calendario…:** el calendario del mundo (meses, semana, lunas y soles): plantillas, **🎲 Generar** uno nuevo o editarlo a mano.
- **Vista de jugadores** (tecla **J**) quita lo del máster, y **Centrar jugadores** hace que la pantalla de jugadores enseñe lo que ves.
- **Relaciones:** abre el mapa de relaciones de la campaña del grupo.

---

## Relaciones y facciones

**Relaciones** en la barra: los PJ, PNJ, facciones y otras notas del mundo como **hexágonos** con su retrato, unidos por sus
relaciones. Es solo para el máster (no se proyecta) y hay **un tablero por campaña**.

- **Poner** a alguien: pulsa su nombre en la columna izquierda (agrupada por facción) y luego un hexágono libre, o arrástralo.
- **Mover:** arrastrando. **Quitar del tablero:** en su panel (la nota no cambia).
- **Relacionar:** pulsa a uno, **Relacionar con…** y pulsa al otro; escribe cómo es la relación y elige su **tono**: bien (verde),
  mal (rojo), tenso (ocre, discontinua), familia (azul) o ninguno (gris).
- Cada relación lleva una **flecha** hacia aquel a quien se refiere. Son **recíprocas**: basta con escribirla en una nota. Si las dos
  notas la tienen, salen dos líneas en paralelo, cada una con su tono y su texto. Pulsar una línea enseña sus textos y permite cambiarlos.
- Las menciones `[[ ]]` del texto de las notas salen como línea punteada (casilla **Menciones**).
- **El panel** de un personaje enseña lo que se sabe de él (historia, trasfondo y el texto de su nota, con su formato), su ficha
  resumida (plegada), sus facciones y sus relaciones.
- Moverse por el tablero: arrastrando el fondo; acercar o alejar con la rueda del ratón o pellizcando. **Encuadrar** enseña a todos.

**Facciones:** una nota con `tipo: facción`. **+ Facción** (columna izquierda) crea su nota en `Facciones/` con el color que elijas.
Se pertenece a una facción de dos formas, que valen las dos: en el panel del personaje (**Añadir a una facción…**, que lo escribe en
su nota) o con un `[[enlace]]` en el apartado «## Miembros» de la nota de la facción. Un personaje puede ser de varias. En el tablero,
cada facción es un **reborde de color**; al pulsar una facción en la columna izquierda se resaltan los suyos. La propia facción también
se puede poner en el tablero y relacionar.

Todo se guarda en las notas, así que también se puede escribir a mano:

```yaml
relaciones:
- "[[Mirela]] (amor no correspondido, tenso)"
- "[[Bram]] (amistad, bien)"
relaciones_pos:
  El vado de las sales: [3, 2]     # su hexágono en el tablero de esa campaña
faccion: "[[Hermandad del Puente]]"
```

También se lee el formato de texto `relaciones: "Tobías (lealtad), Mirela (desconfianza)"`.

---

## Sistema de juego

Cada mundo lleva **su propia copia** del sistema (`Sistema/sistema.yaml`): cambiarla no afecta a otros mundos. Se edita en
**Ajustes → Sistema de juego**:

- **Identidad, dados, iniciativa y nombres** (PG o PV, CA o Defensa…).
- **Características:** la tirada (`3d6`, `4d6kh3`… con una leyenda que explica la notación), el mínimo y el máximo, y el **modificador**:
  ninguno, por **fórmula** (`(valor - 10) // 2`), **por tramos** (3 → −3 … 18 → +3) o de una **columna de una tabla de referencia**.
- **Tablas de referencia:** las tablas que usan las reglas (GAC0 por nivel, ajustes de cada característica, PG, habilidades de ladrón,
  clases, razas…), una nota Markdown por tabla. Se leen en capas: las **de serie** (de ejemplo), las **tuyas** completas fuera del
  repositorio (`ORCO_TABLAS_PRIVADAS`, ver `datos_locales/LEEME.md`) y las **del mundo** (**Editar en este mundo**, **Volver a la
  original**, **Nueva tabla**).
- **Tipos de ficha y sus campos:** PJ, PNJ, criatura, conjuro, regla y los que añadas. Cada campo tiene tipo (texto, número, lista,
  texto largo, tabla o **calculado**), grupo y, si hace falta, un **papel** que la Mesa entiende (vida máxima, defensa, ataque, nivel,
  PX, iniciativa, dado de vida). Una **lista** puede sacar sus opciones de una tabla de referencia.
- **Campos calculados:** una fórmula que se calcula sola al abrir la ficha. Admite cuentas, otros campos, `min`, `max`, redondeos,
  condiciones, `mod(fue)` y `tabla("Tabla", buscado, "Columna")`, que se pueden anidar:
  `tabla("GAC0 por nivel", nivel, tabla("Clases", clase, "Grupo"))`. **Probar con las fichas del mundo** enseña qué da en cada una.
  Si no se puede calcular, vale lo que tenga escrito la nota.
- Renombrar un campo lo renombra en las fichas del mundo; quitarlo no borra sus datos.

**Biblioteca** (Sistema → Biblioteca, o **Sistemas de juego** en la pantalla de mundos): guarda el sistema del mundo para reutilizarlo,
trae otro, duplica uno de serie para hacer tu versión y exporta o importa sistemas en `.zip`. De serie vienen **AD&D 2e**, **OSR mínimo**
y **En blanco**.

---

## Fichas, grimorio y retratos

- **Fichas:** cada PJ, PNJ y criatura del mundo es un `.md` con su nombre (`PJ/Thorin.md`), con los campos del sistema en la cabecera
  y las tablas (armas, equipo…) en el cuerpo. Son los mismos ficheros en la Mesa, en Campaña y en Obsidian. Un bestiario antiguo en
  `bestiario_es.json` se pasa solo a fichas la primera vez; para Foundry, el bestiario se descarga en `/api/mundos/bestiario-foundry.json`.
- **Grimorio:** los monstruos, conjuros y reglas de cada sistema van en tu carpeta de trabajo, en `Grimorios/<sistema>/`, y los
  comparten todos los mundos de ese sistema (las criaturas propias de un mundo van en su `Bestiario/`). Con `ORCO_GRIMORIOS` en el
  `.env` pueden estar en otra carpeta. El grimorio de los manuales no viene incluido (tiene derechos de autor).
- **Retratos:** **📷 Imagen** en la ficha pega o recorta una imagen (o un vídeo corto). Los de PJ, PNJ y criaturas del mundo se guardan
  en `Adjuntos/Retratos/` del mundo, así que viajan con él.

---

## Jugadores en el móvil

**Jugadores** en la barra tiene los **códigos QR** para que los jugadores entren desde el móvil, por la misma Wi-Fi, sin instalar nada:
la **ficha del jugador**, la **pantalla de la mesa** y el **mapa de jugadores**. **Proyectar en la pantalla** pone el QR en la tele para
que lo escaneen todos. En iPhone, iPad, Mac y Windows también vale **`http://orco.local:5001`** (en muchos Android, no: con ellos, el QR).

En la **ficha del móvil**, cada jugador elige su personaje y tiene cuatro pestañas:

- **Ficha:** su ficha resumida, con el modificador de cada característica; pulsar un valor con tirada (ataque, salvaciones, daño)
  tira el dado. Puede **pedir cambios** de un campo (el máster los acepta) y apuntarse daño; curarse lo acepta el máster.
- **Completa:** la ficha entera.
- **Mesa:** los turnos de la iniciativa.
- **Chat:** tiradas y mensajes de todos.

**Jugar por internet:** en **Jugadores**, **Abrir a internet** da un enlace `https` (con Tailscale Funnel) para jugadores que no están
en tu Wi-Fi. Por ese enlace solo se llega a lo de los jugadores; no tiene contraseña, así que ciérralo al acabar. Más detalles en
[`INSTALAR.md`](INSTALAR.md).

---

## Vistas para tablet

**📱 Views** (en la cabecera de la Mesa) abre las vistas para llevar en una tablet, sincronizadas con la Mesa: panel general,
iniciativa, ficha, grimorio con filtros, pizarra, audio y PNJ.

---

## Asistente con IA (opcional)

Si lo instalas (`./install.sh --ia`), el botón 🤖 de la Mesa abre un asistente que responde a tus preguntas citando tus manuales en
PDF. Funciona con **Ollama** (en tu ordenador, gratis) o con una clave de **Claude**. Sin él, todo lo demás funciona igual.

---

## Sin internet

O.R.C.O. funciona **sin conexión**: lleva dentro sus fuentes de letra y todo lo que necesitan sus pantallas. Solo necesitan internet
los vídeos y audios de YouTube, el asistente con la API de Claude y el enlace para jugar por internet.

## Temas

En la barra, **Tema**: **Claro**, **Oscuro**, **Automático** (el de tu sistema) o **Tomo antiguo**.
