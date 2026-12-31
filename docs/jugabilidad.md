# Tráfico, policía, daños y modos

- **Tráfico (`js/trafico.js`):** la posición de cada vehículo depende solo del reloj y la semilla: sale igual en todos los móviles sin gastar red. Si uno se encuentra al jugador delante, frena solo en ese móvil. Tiene en cuenta lo que ocupa el coche si está cruzado, y no cede al empujarlo. Morro con morro más de 2 s, desaparece. Se quita en la sala.
- **Persecución:** pasar a más de 55 km/h a menos de 62 m del centro de la Venta del Alto trae una patrulla. Despistarla da 300 puntos; echarla con un objeto, 400; si te alcanza parado, multa de 250.
- **Daños (`js/danos.js`):** abolladuras donde toca, faros rotos y barro. Solo a la vista. Se arreglan al repostar.
- **Atajos y saltos:** `node fuente/atajos.mjs` los busca y escribe `datos/atajos.json`. **Repetirlo tras regenerar el mapa.** La guía nunca manda por ellos.
- **Saltos de carretera y placas de turbo:** una treintena de cada uno, en el mismo `datos/atajos.json` (`sal` con `t:1`, y `tur`). Los coloca `fuente/atajos.mjs` donde el tramo es recto y sin barranco, en el carril derecho; una de cada cuatro placas, en el contrario, donde viene el tráfico. Después hay que pasar `node pruebas/saltos.mjs --quita`, que prueba cada salto a 57, 90 y 129 km/h y retira los que sacan al coche de la carretera.
  - Al salir por el borde alto, el coche sale lanzado con la pendiente de la rampa y un cuarto más: entre 0,6 y 1,5 s en el aire. En vuelo se puede enderezar un poco.
  - La placa da 16 km/h al momento y 1,6 s de turbo. Vale también para los rivales de la máquina y sigue puesta en «solo correr», porque es parte de la carretera.
- **Recorridos:** carrera completa, tres etapas o campeonato (10, 7, 5, 4, 3, 2 y 1 puntos por etapa).
- **Repetición:** diez posiciones por segundo de cada coche en `Cinta`; los momentos los apunta `anota()`.
- **Foto del podio:** delante del ayuntamiento de Nerva, para compartir.
- **Rebufo:** a menos de 19 m detrás de otro coche y en su línea, empuja un poco y se carga en 1,2 s; al salirse para adelantar, da un tirón de un segundo y 30 puntos. `rebufo()` en `js/juego.js`. No vale con el tráfico.
- **Voz (`js/copiloto.js`):** solo grabaciones de un amigo. Primero cantó giros y curvas con la voz del móvil y se quitó porque cansaba; después soltó guasa con esa misma voz y se quitó porque sonaba a robot (31/12/2026). **No volver a poner voz artificial.** Para orientarse queda el cartel de arriba.
- **Vibración:** golpes, campo, derrape cargado, saltos, dados, salida y meta. Se quita en Ajustes. En iPhone el navegador no la ofrece.
- **Fiesta de llegada:** al llegar, el coche se para y salen en el cajón los que ya han llegado, en su orden; se actualiza si llega alguien más. A los seis segundos, la clasificación. `festeja()` y `cuadroFiesta()`. Quien ha llegado y está parado no estorba a los demás.
- **Gritos de salida:** «¡Maricón el último!», «¡Corre, que vienen los fachas!» y «¡Me voy, me voy, que mañana es otro día!», elegidos por Salvador. Salen escritos, uno por carrera según la semilla, así que en la sala todos leen el mismo. Con voz solo si el amigo los graba.
- **Salida perfecta:** pisar el acelerador en los 1,25 s antes del grito de salida da un tirón y 50 puntos. Antes, ninguna penalización.
- **Por los pelos:** pasar a menos de 1,15 m de un vehículo del tráfico, a más de 61 km/h y sin tocarlo, da un empujoncito y 25 puntos, una vez por vehículo. Medido con el piloto automático: seis en cinco minutos.
- **Con objetos o solo correr** (`op.obj`): el segundo quita cajas, gatos, policías, persecución y gasolina. El tráfico se elige aparte. Lo decide quien organiza la sala.
- **El cuñado:** cada golpe de más de 4,5 m/s que no sea siniestro saca un cartel, como mucho cada 3,2 s (`frase()` en `js/copiloto.js`): el texto de la grabación que suene o, si no toca, una frase del cuñado, solo escrita.
- **Cámara:** el coche va pegado abajo (`setViewOffset` de −0,085) y la cámara, algo más alta, para que no tape la carretera.
- **Sin tráfico:** botón en el menú y casilla en la sala. Lo que se elige se recuerda.
- **Carteles:** en carrera, fondo al 30-35 % y letra entera con sombra.

## Voces grabadas

- `voces/*.m4a`: 26 trozos de notas de voz de un amigo, con su permiso (31/12/2026). Solo se han cortado e igualado de volumen; la voz no está transformada. Los originales no se guardan aquí, ni su nombre.
- Se dejó fuera lo que habla de su familia y de su vida.
- `js/copiloto.js`: `D` es lo que dice cada una y `V`, en qué situación sale. Lo que no está grabado no se dice.
- **Añadir una:** archivo en `voces/`, línea en `D`, situación en `V` y nombre en la lista de `sw.js`.
- Los textos se sacaron con un transcriptor automático: conviene que alguien los repase de oído.
