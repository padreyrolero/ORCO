# O.R.C.O. — Organizador Rolero de Campañas OSR

Una sola herramienta para llevar una campaña OSR: **Campaña** (tus notas en Markdown, compatibles con Obsidian),
**Mapa** (mapas de hexes con niebla, grupos, viaje, clima y encuentros), **Mesa** (iniciativa, grimorio, multimedia)
y **Pantalla** de jugadores para la tele o un segundo monitor.

## Instalar

Necesitas **Python 3.10 o superior** (`python3 --version` en la terminal lo dice). En un Mac, el Python que trae el sistema suele
ser más antiguo: instala uno reciente (desde python.org o con `brew install python`) antes de ejecutar `./install.sh`.

**1. Descargar O.R.C.O.** Con git (recomendado: así se actualiza con una orden):

```bash
git clone https://github.com/padreyrolero/ORCO.git
cd ORCO
```

En un Mac sin git, la primera vez te ofrece instalar las «herramientas de línea de comandos»: acepta. Sin git, también vale
descargar el `.zip` desde la página del repositorio (botón **Code → Download ZIP**) y descomprimirlo.

**2. Instalar y arrancar** (dentro de la carpeta de O.R.C.O.; la instalación necesita internet, el uso no):

- **Linux o Mac:** `./install.sh` y luego `./run.sh`
- **Windows:** `install.bat` y luego `run.bat`

**Actualizar** a la última versión: `git pull` dentro de la carpeta y vuelve a arrancar con `./run.sh` (o `run.bat`), que instala
lo que haga falta.

O.R.C.O. funciona **sin internet**: lleva dentro sus fuentes de letra y todo lo que necesita. Solo los vídeos y audios de
YouTube y el asistente con IA de la API de Claude necesitan conexión.

Cuando el servidor está listo se abre el navegador en `http://127.0.0.1:5001/intro` (un vídeo de presentación de unos 10 segundos; se salta con **Esc** y se puede
desactivar con «No volver a mostrar»; para verlo otra vez, `/intro?forzar=1`) y después pasa a `/master`. La pantalla de jugadores está en `/player/screen`; ábrela en
la tele o en un segundo monitor.

## Jugadores en el móvil

Los jugadores entran desde su móvil por la **Wi-Fi** de la mesa, sin internet. Al arrancar, la consola enseña la dirección
(`http://192.168.x.x:5001/view/ficha`), y la página **Jugadores** (en la barra, en la Mesa y en la pantalla de mundos) tiene los
**códigos QR** de la ficha del jugador, la pantalla de la tele y el mapa de jugadores. **Proyectar en la pantalla** pone el QR
en la tele para que lo escaneen todos.

- **Sin QR:** en la misma Wi-Fi también vale `http://orco.local:5001/view/ficha?elegir=1` (iPhone, iPad, Mac y Windows lo entienden;
  muchos Android no, y con ellos mejor el QR). Si en la red hay otro O.R.C.O., el segundo será `orco-2.local`; el nombre se cambia con
  `ORCO_NOMBRE_LOCAL` en el `.env` («no» para no anunciarlo).
- Todos en la **misma Wi-Fi** que el ordenador; las redes de invitados suelen aislar los aparatos.
- La primera vez, Windows y Mac preguntan si Python puede recibir conexiones: acepta. En Linux con `ufw`: `sudo ufw allow 5001/tcp`.
- Con **Tailscale** también sale su dirección, para jugar desde fuera de casa.
- **Jugar desde internet sin Tailscale:** en **Jugadores**, «Abrir a internet» da un enlace `https` (Tailscale Funnel) que no tiene
  contraseña. Por ese enlace **solo** se llega a lo de los jugadores: su ficha, la iniciativa (sus PG y su estrés), el turno, el chat,
  las tiradas, las peticiones al máster y la pantalla de jugadores. La Mesa, Campaña, Mapa, Ajustes, Mundos y el resto de lo del
  máster quedan cerrados (las páginas llevan a la ficha y la API responde 403). Ciérralo al acabar la partida.

## Mundos

Tras la intro aparece la **pantalla de mundos**. Un mundo es una carpeta con su propio mapa, sus tablas de encuentros, su bestiario y
sus campañas; todos viven dentro de la carpeta madre (`ORCO_CAMPANAS` en `.env`, por defecto `ejemplo/Partidas`).

- **Entrar** abre la Mesa con ese mundo; **Mapa** abre directamente su mapa.
- **＋ Nuevo mundo** crea la carpeta con su estructura y un primer mapa en blanco (tamaño, escala y terreno a tu gusto), y se abre
  para dibujarlo. Cada mundo guarda su sistema de juego en `MUNDO.md`.
- **Qué es un mundo.** Una carpeta, dentro de tu carpeta de trabajo, con un `MUNDO.md` (es su marca: nombre, sistema y descripción en la
  cabecera). El **mapa es opcional**: un mundo sin `Mapas/<nombre>-hex.json` funciona para fichas, campañas y notas (en la pantalla de mundos
  sale «sin mapa» y no tiene botón Mapa). Las carpetas con mapa pero sin `MUNDO.md` (de versiones anteriores) se siguen reconociendo.
  Así que puedes traer los tuyos copiando su carpeta. Estructura habitual:

  ```
  Mi mundo/
    MUNDO.md             la marca del mundo
    Sistema/             la copia del sistema de juego (sistema.yaml), el catálogo de equipo (Equipo.md)
                         y las categorías del PNJ rápido (Categorías de PNJ/)
    Tablas/              tablas aleatorias (rumores, clima…): una nota por tabla
    Mapas/               <nombre>-hex.json (opcional) y Fichas/ de los hexes
    Bestiario/ PJ/ PNJ/  una ficha .md por criatura, personaje jugador o no jugador
    Campañas/            una carpeta por campaña con su CAMPANA.md
    Encuentros/          tablas de encuentros por terreno
    Calendario.json      el calendario del mundo
    Adjuntos/Retratos/   los retratos de sus PJ, PNJ y criaturas (una carpeta por tipo)
    Mesa/                el historial del chat y las tiradas (y las sesiones guardadas como nota)
  ```

  Si una carpeta tiene varias de esas subcarpetas pero le falta el `MUNDO.md`, la pantalla de mundos te avisa y ofrece **Convertir en
  mundo** (le añade `MUNDO.md` y lo que falte). Una nota cualquiera dentro de `Bestiario/`, `PJ/` o `PNJ/` solo cuenta como ficha si su
  cabecera (frontmatter) tiene datos propios (`nombre`, `dg`, `ca`…); sin cabecera, o con solo etiquetas, se ignora.
- **Ajustes del mundo** (página `/ajustes`): se llega con el botón **Ajustes** de cada tarjeta de mundo (que lo activa) o con **Ajustes**
  en la barra de arriba cuando ya estás dentro. Reúne todo lo del mundo en una sola página: **General** (nombre, descripción y género, el
  que proponen por defecto las tablas), **Sistema de juego** (abrir su editor), **Herramientas de la Mesa** (antorcha, encuentros, tablas
  aleatorias, equipo, PNJ rápido d30 y calculadora de PX, que necesita un campo de PX en las fichas de criatura y de PJ; se guardan al marcar), **Campañas**, **Tablas aleatorias**,
  **Encuentros**, **Archivos** y **Borrar mundo**. Lo general y las herramientas van en la cabecera de su `MUNDO.md` (`genero:` y
  `herramientas:`, solo lo que cambies). Un sistema puede sugerir herramientas por defecto con una clave `herramientas:` en su
  `sistema.yaml`; lo que no diga, encendido.
- **Encuentros (Mesa → ⚔️ Encuentro):** elige una tabla de `Encuentros/` del mundo (Markdown con una tabla `| 2d10 | Encuentro | Número | Notas |`;
  la primera celda de la cabecera es el dado) y pulsa **Tirar encuentro**: sale la fila, cuántos aparecen, su ficha del bestiario (DG, CA,
  GAC0, ataques, moral, PX), la reacción, la distancia y la sorpresa (con las reglas de AD&D 2e si el sistema es de esa familia; si no, las
  de B/X), y **A la iniciativa** añade el grupo con sus PG tirados.
- **Tablas aleatorias:** **Ajustes → Tablas aleatorias** las crea, edita y borra (rumores, ganchos, encuentros, detalles de lugar, PNJ,
  objetos o libres; con el dado que quieras). **✨ Proponer entradas** rellena un borrador según el tipo y el género (fantasía, contemporáneo,
  ciencia ficción, terror, postapocalíptico) a partir de plantillas, o con IA si la tienes instalada; luego lo retocas. En la Mesa se tiran
  desde la pestaña **🎲 Tablas**, que marca las ya usadas y las reinicia; ahí mismo, **+ Nueva tabla** y **✏️ Editar** llevan al editor de Ajustes.
- **Tablas, equipo y categorías de PNJ** son notas del mundo, así que viajan con él y se pueden editar también en Obsidian. En una tabla,
  cada entrada es una línea `- [ ] texto ^t3`: la `[x]` marca las ya usadas en mesa y el `^t3` es su identificador (no lo borres; las líneas
  nuevas que escribas a mano lo reciben solas). Los PJ y PNJ son fichas `.md` de las carpetas `PJ/` y `PNJ/` del mundo: se crean desde la Mesa (**+ Nuevo**, **🎲 PNJ rápido**) o desde Campaña (sección **Personajes**, botón **+**), y son los mismos ficheros en todas partes (también en Obsidian). Si vienes
  de una versión anterior, lo que estuviera en la base de datos pasa una sola vez al primer mundo que abras.
- **Carpeta de trabajo:** es la carpeta de la que cuelgan todos tus mundos. Arriba de la pantalla de mundos, **Cambiar…** abre un explorador de
  carpetas del ordenador donde está instalado O.R.C.O. (con **Carpeta nueva** para estrenar una) y la elegida se recuerda entre arranques;
  `ORCO_CAMPANAS` en `.env` solo es la carpeta inicial. **Copiar ruta** te da la ruta para abrirla con tu editor de Markdown (los mundos son
  carpetas y ficheros normales, también compatibles con Obsidian) o para copiarla y pasársela a alguien; si abres O.R.C.O. en el propio ordenador,
  **Abrir en el explorador** la abre directamente. Elegir carpeta solo se puede desde tu red local o Tailscale, no por internet.
- **Archivos:** **Ajustes → Archivos** enseña la carpeta del mundo con una explicación de cada cosa (qué es `MUNDO.md`,
  para qué sirve `Sistema/`, `Bestiario/`…) y deja leer los ficheros de texto. Solo se mira; para editar, usa O.R.C.O. u Obsidian.
- **Borrar un mundo:** **Ajustes → Borrar mundo…** avisa de lo que se quita (ficheros, fichas, campañas, mapa) y pide escribir el nombre del mundo.
  La carpeta no se destruye: pasa a `.trash` dentro de tu carpeta de trabajo y se recupera copiándola de vuelta.
- **Campañas:** **Ajustes → Campañas** lista las campañas del mundo (con sus grupos y su fecha) y crea otras. Varias
  campañas pueden compartir mundo: cada una lleva su propio grupo en el mapa, su fecha y su diario. Una campaña es un `CAMPANA.md`; es de un
  mundo si está dentro de su carpeta (normalmente en `Campañas/`) o si declara `mundo: Nombre` en su cabecera, aunque esté en otro sitio.
- **Mapa de relaciones** (Mapa → **Relaciones**; solo para el máster, no se proyecta): los PJ, PNJ y otras notas del mundo como
  hexágonos con su retrato, unidos por sus relaciones. Hay un tablero por campaña. Se pone a alguien pulsando su nombre a la izquierda y
  luego un hexágono (o arrastrándolo), se mueve arrastrándolo, y se relaciona con «Relacionar con…». Todo se guarda en las notas, así que
  también se puede escribir a mano en Obsidian:

  ```yaml
  relaciones:
  - "[[Mirela]] (amor no correspondido, tenso)"
  - "[[Bram]] (amistad, bien)"
  relaciones_pos:
    El vado de las sales: [3, 2]      # su hexágono en el tablero de cada campaña
  ```

  El texto entre paréntesis es libre; el tono del final (`bien`, `mal`, `tenso` o `familia`) da el color de la línea. Las relaciones son
  recíprocas: basta con escribirla en una de las dos notas, y si las dos la tienen se ve una sola línea con los dos textos. También se lee el
  formato de texto `relaciones: "Tobías (lealtad), Mirela (desconfianza)"`. Las menciones `[[ ]]` del texto salen como línea punteada.
  Cada línea lleva una flecha hacia aquel a quien se refiere; si las dos notas la tienen, salen dos líneas en paralelo, cada una con su tono.

  **Facciones:** una nota con `tipo: facción` (la plantilla «Facción» de Campaña). Se pertenece de dos formas, que valen las dos:
  `faccion: "[[Hermandad del Puente]]"` en la nota del personaje (una lista para varias) o un `[[enlace]]` en el apartado «## Miembros» de la
  facción. En el tablero, cada facción es un reborde de color alrededor de sus miembros (su color sale solo o del `color: "#3f767c"` de su
  nota); la lista de la izquierda se agrupa por facción, y al pulsar una facción se resaltan los suyos. La propia facción también se puede
  poner en el tablero y relacionar. Desde el panel de un personaje se le añade o se le quita una facción (en su nota). **+ Facción** (arriba
  a la derecha del tablero, o «Otra nueva…» en el panel de un personaje) crea la nota de la facción en `Facciones/`, con su color.

  Al pulsar a alguien, el panel enseña lo que se sabe de él: los textos largos de su ficha (historia, trasfondo…) y el texto de su nota, con
  su formato; debajo, plegado, el resumen de su ficha.
- **Calendario:** cada mundo tiene el suyo en `Calendario.json`. Se edita en el Mapa, panel **Viaje** → **Calendario…**: meses con sus
  días, su mes real equivalente (el clima del d30 se tira por ese mes) y su estación; los días de la semana; y el cielo, con lunas (ciclo y
  fase) y soles. Hay plantillas del calendario común y del de Aethelgard. La fecha de cada campaña lleva día, mes y año; un mundo sin
  calendario usa el común.
- **Sistema de juego:** cada mundo lleva su propia copia en `Sistema/sistema.yaml` (dados, iniciativa, nombres como PG o CA y los
  campos de la ficha). Se crea sola, copiando el de la biblioteca: los de serie están en `sistemas/` y los tuyos puedes guardarlos
  en `<tus mundos>/Sistemas/`. Cambiar la copia de un mundo no afecta a los demás; en la carpeta hay un `LEEME.md` con el formato.
  Se edita en **Sistema** (en la barra): dados, iniciativa, nombres y los campos de cada tipo de ficha. Si renombras un campo, se
  renombra también en las fichas del mundo; si lo quitas, sus datos se quedan en las fichas.
  En **Sistema → Biblioteca** guardas el sistema del mundo para reutilizarlo, traes otro a este mundo, duplicas uno de serie para
  hacer tu versión (sigue sus mismas reglas) y lo exportas o importas en `.zip` para pasárselo a otra persona. Al crear un mundo
  eliges con qué sistema de la biblioteca empieza, o **Diseñar uno nuevo** a partir de una base («En blanco», «OSR mínimo», AD&D 2e
  o uno tuyo): el mundo nace con su copia y se abre el editor. La biblioteca también está en la pantalla de mundos, en
  **Sistemas de juego**: los tuyos se editan ahí directamente; los de serie se ven y se duplican.
- **Fichas:** cada PJ, PNJ y criatura es **un `.md`** con su nombre (`PJ/Thorin.md`, `Bestiario/Lobo huargo.md`), con los campos que
  marca el sistema del mundo en el frontmatter y las tablas (armas, equipo…) en el cuerpo. Se editan en O.R.C.O. o en Obsidian. Un
  bestiario antiguo en `bestiario_es.json` se pasa solo a fichas la primera vez; para Foundry, el JSON se descarga en
  `/api/mundos/bestiario-foundry.json`.
  Los PNJ que guardas desde el generador de la Mesa también son fichas, en `PNJ/`.
- El módulo Campaña (las notas) trabaja sobre la carpeta del mundo activo.
- **Grimorio:** los monstruos, conjuros y reglas de cada sistema viven en la carpeta de trabajo, en `Grimorios/<id del sistema>/`
  (`Monstruos/`, `Conjuros/`, `Reglas/`, `Retratos/`), y los comparten todos los mundos de ese sistema; las criaturas propias de un
  mundo van en su `Bestiario/`. La primera vez que se usa un sistema se copia ahí el grimorio que traiga O.R.C.O. (con sus retratos);
  si no trae, se crea vacío. Son notas Markdown: se amplían con **+ Nuevo** en las pestañas Conjuros y Reglas de la Mesa (con una plantilla de
  sus campos), copiando ficheros o desde Obsidian. El botón **📷 Imagen** de la ficha vale para monstruos, conjuros y reglas (las imágenes
  del grimorio van en su `Retratos/`).
  Conjuros y reglas se editan con un **formulario según el sistema**: su `sistema.yaml` define las fichas `conjuro` y `regla` (en AD&D 2e:
  clase Mago/Clérigo, nivel, escuela y esfera; se cambian en el editor de Sistema). Si la copia del sistema de un mundo es anterior y no
  las trae, se usan las del sistema de serie con el mismo id; si el sistema no las define, se edita el Markdown en bruto.
  Si prefieres tenerlos en otro sitio (por ejemplo fuera de tu vault de Obsidian), pon `ORCO_GRIMORIOS=/ruta/a/Grimorios` en el `.env`.
- **Tablas de referencia** (GAC0, ajustes de cada característica, habilidades de ladrón…): las de AD&D que trae O.R.C.O. son de ejemplo. Para usar las de tu manual sin publicarlas, ponlas en una carpeta tuya (`<carpeta>/adnd2e/`, una nota por tabla) y `ORCO_TABLAS_PRIVADAS=<carpeta>` en el `.env`. Mira `datos_locales/LEEME.md`.
- **Historial de la mesa:** cada tirada y cada mensaje del chat se guardan en el propio mundo (`Mesa/registro.jsonl`), así que viajan
  con él. En la Mesa, panel **🎲 Mesa → 📜 Historial de la mesa** enseña los días de partida y todo lo que pasó (mensajes secretos
  incluidos: es solo del máster, no se ve por el enlace público); **💾 Guardar como nota** deja ese día en `Mesa/Sesión AAAA-MM-DD.md`.
- **Copia del mundo (.zip):** en **Ajustes → Copia del mundo**, «Descargar el mundo» baja la carpeta entera en un `.zip` (con la casilla,
  también el grimorio del sistema; no la marques si vas a compartirlo, porque puede llevar material con derechos de autor). En la pantalla
  de mundos, **Importar un mundo (.zip)** lo mete en tu carpeta de trabajo sin pisar nada (si el nombre existe, le añade «(2)»); si trae
  grimorio y aún no tienes el de ese sistema, lo instala, y si ya lo tienes, respeta el tuyo. Ninguna de las dos se puede usar por internet.
- **Retratos:** al poner una imagen (o un vídeo corto) a un PJ, PNJ o criatura del mundo, se guarda dentro del mundo, en
  `Adjuntos/Retratos/<PJ|PNJ|Bestiario>/`, y la ficha apunta a `/mundo/retratos/…`; así el mundo se copia o se exporta con sus imágenes.
  Los retratos que estaban dentro del programa (versiones anteriores) pasan solos al mundo la primera vez que se abre. Los de los monstruos
  del grimorio del sistema siguen con el grimorio.
- **Campaña, panel izquierdo:** arriba, **Personajes** con los PJ y PNJ del mundo (y **+** para crear uno, ya como ficha de su sistema); debajo, el árbol de la carpeta del mundo, carpetas vacías incluidas, con `Sistema/` al final como configuración.
- **Editor de notas (Campaña):** cada nota enseña arriba su **título** (el nombre del fichero; cambiarlo actualiza los `[[enlaces]]` que la
  apuntan) y sus **propiedades** como formulario (si la nota es una ficha de PJ, PNJ o criatura, con los campos de su sistema). Cuatro modos:
  **Visual** (escribes viendo el resultado, con barra para títulos, negrita, listas, casillas, enlaces a notas, imágenes, avisos, columnas y
  tablas; escribir `[[Nota]]` enlaza y **Intro** en una línea vacía sale de un aviso o columna), **Markdown** (el fichero en bruto, con la
  cabecera), **Dividido** (Markdown y vista a la vez) y **Leer**. Las columnas se guardan como avisos anidados que Obsidian entiende:
  `> [!columnas]` y dentro un `> > [!col]` por columna. A la derecha, las relaciones: quién enlaza aquí, a qué enlaza la nota y sus etiquetas.
  El modo Visual guarda en Markdown estándar y puede retocar detalles de formato (marcas de lista, espacios) en las notas que edites con él.
- Para volver a la pantalla de mundos, pulsa el nombre del mundo (🌍) arriba en la Mesa, o el nombre junto a «Mapa».

## Primer arranque: el ejemplo de Aethelgard

Sin configurar nada, O.R.C.O. arranca con **datos de ejemplo** (carpeta `ejemplo/`):

- **Mapa:** el continente de Aethelgard y El Gris, con el grupo de ejemplo en Saloburgo.
- **Campaña:** «El vado de las sales», dentro del mundo (**Ajustes → Campañas**; las notas, en el módulo Campaña).
- **Encuentros y bestiario:** las tablas de encuentros por terreno y el bestiario, para llevar encuentros a la Mesa.

Prueba esto:

1. **Mapa**, botón **Viaje**: «Clima del día» (si tienes las tablas d30) y «Tirar el día». Si sale un encuentro, «→ Mesa» lo mete en la iniciativa.
2. **Mesa**, pestaña Web: **Proyectar mapa** lo pone en la pantalla de jugadores con la niebla.
3. **Campaña**: abre `SESION_ACTUAL`, escribe y pulsa **Proyectar** para enseñarlo a los jugadores.

## Usar tus propios datos

Copia `.env.ejemplo` como `.env` y descomenta lo que necesites. Lo principal es `ORCO_CAMPANAS`, la carpeta de tus
campañas. Puede ser una carpeta de tu vault de Obsidian: O.R.C.O. lee y escribe los mismos ficheros `.md`.

Cada campaña es una carpeta con `CAMPANA.md`. Si además tiene `SESION_ACTUAL.md`, `SESION_SIGUIENTE.md`, `PJS.md` y
`PNJS.md`, salen como accesos directos.

## Opcional

- **Asistente con IA** (consultas a tus manuales en PDF): `./install.sh --ia` e instalar [Ollama](https://ollama.com).
- **Grimorio:** los monstruos, conjuros y reglas van en `resources/<sistema>/` como Markdown. No se incluyen, porque
  son texto de manuales con derechos; consulta `contributing.md` para el formato.
- **Tablas d30** (rasgos naturales, lugares, clima): vienen incluidas en la carpeta `d30/`, traducidas del contenido abierto del
  *d30 Sandbox Companion* y el *d30 DM Companion* (licencia OGL 1.0a, texto y avisos en `d30/ogl.html`). Para usar otra copia, indica su
  carpeta en `D30_DIR`.

## Temas

Arriba a la derecha (o junto a «Campaña · Mapa» en la Mesa) se elige **Claro**, **Oscuro**, **Automático** (el del
sistema) o **Tomo antiguo**, el tema clásico de AD&D.
