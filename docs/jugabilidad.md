# Tráfico, policía, daños y modos

- **Tráfico (`js/trafico.js`):** la posición de cada vehículo depende solo del reloj y la semilla: sale igual en todos los móviles sin gastar red. Si uno se encuentra al jugador delante, frena solo en ese móvil. Tiene en cuenta lo que ocupa el coche si está cruzado, y no cede al empujarlo. Morro con morro más de 2 s, desaparece. Se quita en la sala.
- **Persecución:** pasar a más de 55 km/h a menos de 62 m del centro de la Venta del Alto trae una patrulla. Despistarla da 300 puntos; echarla con un objeto, 400; si te alcanza parado, multa de 250.
- **Daños (`js/danos.js`):** abolladuras donde toca, faros rotos y barro. Solo a la vista. Se arreglan al repostar.
- **Atajos y saltos:** `node fuente/atajos.mjs` los busca y escribe `datos/atajos.json`. **Repetirlo tras regenerar el mapa.** La guía nunca manda por ellos.
- **Recorridos:** carrera completa, tres etapas o campeonato (10, 7, 5, 4, 3, 2 y 1 puntos por etapa).
- **Repetición:** diez posiciones por segundo de cada coche en `Cinta`; los momentos los apunta `anota()`.
- **Foto del podio:** delante del ayuntamiento de Nerva, para compartir.
