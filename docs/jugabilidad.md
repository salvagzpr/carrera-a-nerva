# Tráfico, policía, daños y modos

- **Tráfico (`js/trafico.js`):** la posición de cada vehículo depende solo del reloj y la semilla: sale igual en todos los móviles sin gastar red. Si uno se encuentra al jugador delante, frena solo en ese móvil. Tiene en cuenta lo que ocupa el coche si está cruzado, y no cede al empujarlo. Morro con morro más de 2 s, desaparece. Se quita en la sala.
- **Persecución:** pasar a más de 55 km/h a menos de 62 m del centro de la Venta del Alto trae una patrulla. Despistarla da 300 puntos; echarla con un objeto, 400; si te alcanza parado, multa de 250.
- **Daños (`js/danos.js`):** abolladuras donde toca, faros rotos y barro. Solo a la vista. Se arreglan al repostar.
- **Atajos y saltos:** `node fuente/atajos.mjs` los busca y escribe `datos/atajos.json`. **Repetirlo tras regenerar el mapa.** La guía nunca manda por ellos.
- **Recorridos:** carrera completa, tres etapas o campeonato (10, 7, 5, 4, 3, 2 y 1 puntos por etapa).
- **Repetición:** diez posiciones por segundo de cada coche en `Cinta`; los momentos los apunta `anota()`.
- **Foto del podio:** delante del ayuntamiento de Nerva, para compartir.
- **Rebufo:** a menos de 19 m detrás de otro coche y en su línea, empuja un poco y se carga en 1,2 s; al salirse para adelantar, da un tirón de un segundo y 30 puntos. `rebufo()` en `js/juego.js`. No vale con el tráfico.
- **Voz con guasa (`js/copiloto.js`):** al principio cantaba giros y curvas; se quitó el 31/12/2026 porque cansaba, y para orientarse queda el cartel de arriba. Ahora solo comenta porrazos, trompos, saltos, derrapes largos, multas y averías. Las frases son propias, de humor andaluz, con la voz del móvil: no se usan grabaciones ni se imita la voz de nadie. Se barajan para no repetir y hay un tiempo mínimo entre ellas.
- **Vibración:** golpes, campo, derrape cargado, saltos, dados, salida y meta. Se quita en Ajustes. En iPhone el navegador no la ofrece.
- **Fiesta de llegada:** al llegar, el coche se para y salen en el cajón los que ya han llegado, en su orden; se actualiza si llega alguien más. A los seis segundos, la clasificación. `festeja()` y `cuadroFiesta()`. Quien ha llegado y está parado no estorba a los demás.
- **Salida perfecta:** pisar el acelerador en los 1,25 s antes del «¡Arsa!» da un tirón y 50 puntos. Antes, ninguna penalización.
- **Por los pelos:** pasar a menos de 1,15 m de un vehículo del tráfico, a más de 61 km/h y sin tocarlo, da un empujoncito y 25 puntos, una vez por vehículo. Medido con el piloto automático: seis en cinco minutos.
- **Con objetos o solo correr** (`op.obj`): el segundo quita cajas, gatos, policías, persecución y gasolina. El tráfico se elige aparte. Lo decide quien organiza la sala.
- **El cuñado:** cada golpe de más de 4,5 m/s que no sea siniestro saca una frase suya, con voz y en un cartel, como mucho cada 3,2 s (`frase()` en `js/copiloto.js`). Sale el cartel aunque el móvil no tenga voz.
- **Cámara:** el coche va pegado abajo (`setViewOffset` de −0,085) y la cámara, algo más alta, para que no tape la carretera.
- **Sin tráfico:** botón en el menú y casilla en la sala. Lo que se elige se recuerda.
- **Carteles:** en carrera, fondo al 30-35 % y letra entera con sombra.

## Voces grabadas

- `voces/*.m4a`: 26 trozos de notas de voz de un amigo, con su permiso (31/12/2026). Solo se han cortado e igualado de volumen; la voz no está transformada. Los originales no se guardan aquí, ni su nombre.
- Se dejó fuera lo que habla de su familia y de su vida.
- `js/copiloto.js`: `D` es lo que dice cada una y `V`, en qué situación sale. En los golpes, una vez la grabación y otra el cuñado con la voz del móvil; en lo demás manda la grabación, y la voz del móvil cubre lo que no está grabado (salida, multa, reserva).
- **Añadir una:** archivo en `voces/`, línea en `D`, situación en `V` y nombre en la lista de `sw.js`.
- Los textos se sacaron con un transcriptor automático: conviene que alguien los repase de oído.
