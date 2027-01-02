# Pruebas

Preparación: `npm i three@0.188.0 meshoptimizer aedes ws`, Playwright para Python y Chrome. Servir la carpeta con `python3 -m http.server 8124` (otro puerto, con `PUERTO=…` delante de la prueba).

- `node pruebas/geometria.mjs`: las cinco rutas llegan, sin casas ni edificios en medio, atajos sin precipicios, y con gasolinera cada 2,8 km como mucho.
- `node pruebas/saltos.mjs`: cada salto a tres velocidades; nadie acaba fuera de la carretera ni contra algo.
- `node pruebas/caza.mjs`, `python3 pruebas/caza.py`, `sala-caza.py` y `tele-caza.py`: policía y ladrones (`docs/policia-y-ladrones.md`).
- `node pruebas/fisica.mjs`: volante, aceleración, frenada, derrape, muros y árboles a 10, 20 y 60 imágenes por segundo, y tráfico.
- `python3 pruebas/mandos.py`, `tumba.py`, `crono.py` y `juntos.py`, y `node pruebas/rival.mjs`: controles, borde de la carretera, contrarreloj y dos móviles viendo lo mismo.
- `python3 pruebas/objetos.py`: dados, cada objeto, reserva, mirar atrás y flecha.
- `python3 pruebas/carrera.py`: cinco carreras completas con piloto automático, una por coche.
- `python3 pruebas/actualiza.py`: al publicar otra versión, el juego se pone al día antes del menú; sin red, abre con la guardada.
- `python3 pruebas/guardado.py`: todo lo que pide el juego está en la lista de `sw.js` con la misma versión. Si no, sin cobertura no abre.
- `python3 pruebas/cine.py`: presentación, en sala y contra la máquina.
- `python3 pruebas/tele.py`: tele y dos móviles, con las dos vistas.
- `node pruebas/intermediario.mjs` y `python3 pruebas/red.py` (también con `sinrtc`): sala, salida, objetos, corte de red, entrada tardía, abandono de quien organiza y mensajes basura.

Resultado del 31/12/2026, tercera versión: superadas todas. El piloto automático tarda entre 7,2 y 7,9 minutos. En `red.py`, la hora de quien entra tarde se corrigió después y se comprobó aparte, con tres ventanas.

Resultado del 31/12/2026, cuarta versión: superadas geometría, física, objetos, cinco carreras (7,1 a 7,8 minutos), presentación y sala. La voz del copiloto y la vibración no se pueden probar sin un móvil.

Sin tarjeta gráfica, con cuatro ventanas, cada imagen tarda cerca de un segundo: las esperas de las pruebas son largas por eso. No lanzar otra cosa a la vez.

Sin probar en esta versión: móviles reales, tele real, iPhone, inclinación, mando de consola y el sonido de oído.

Resultado del 31/12/2026, quinta versión: superadas geometría, objetos, cinco carreras, mandos fáciles, golpe de palanca y música simulada entre dos móviles. Sala: encuentro, salida, posiciones, objetos y reconexión, bien. Con cuatro ventanas, la entrada tardía falló una vez con el ordenador saturado (un segundo por imagen); repetida con dos, entrada tardía, relevo de quien organiza y llegada, bien. En Chrome real con batería, 36 imágenes por segundo en Julio César, con motor y SoundCloud sonando. Sin probar en móviles reales.

Séptima versión, 31/12/2026: superadas geometría, física y cinco carreras (412 a 491 s) con el relieve nuevo. Las caídas del piloto automático están en la sierra, igual que en la versión anterior.

Resultado del 1/1/2027, La Puebla ampliada: superadas geometría, física, saltos de los dos mapas (31 saltos y 67 placas en La Puebla), los seis circuitos sin obstáculos, una carrera por circuito con rivales (de 5,6 a 6,1 minutos las dos abiertas, con el piloto automático) y la sala con dos ventanas y mapas distintos.

Resultado del 1/1/2027, versiones 29 y 30: superadas mandos, borde de la carretera, dos móviles, sala con y sin conexión directa, policía y ladrones, objetos, tele, presentación, circuitos 0 y 4, contrarreloj, física, geometría y saltos. Las pruebas de varias ventanas ya no dibujan: van diez veces más rápido.

Resultado del 2/1/2027, versión 33, ya sin La Puebla: superadas mandos, borde de la carretera, contrarreloj, dos móviles, objetos, policía y ladrones solo y en sala de tres, cinco carreras, física, geometría y saltos.

Resultado del 2/1/2027, versión 34: superadas geometría, física, saltos, policía y ladrones (programa, solo y sala de tres), rival, mandos, borde de la carretera, contrarreloj, objetos, dos móviles, cinco carreras y guardado. `crono.py`, `juntos.py`, `sala-caza.py` y `red.py` necesitan `node pruebas/intermediario.mjs` en marcha; sin él fallan o se quedan esperando. **Sin medir:** fluidez de la calidad «Ultra» y de los coches nuevos en un equipo de verdad.
Resultado del 2/1/2027, versión 36: superadas geometría, física, policía y ladrones (programa, solo y sala), rival, guardado, mandos, borde de la carretera, objetos, presentación, dos móviles, contrarreloj, tele y cinco carreras. **`crono.py` necesita el intermediario recién arrancado:** si ya han pasado otras pruebas por él, la tabla general trae marcas de antes y falla «cada categoría tiene su orden».
