# Funcionamiento

## Reglas

- Gana quien antes llega a la plaza de Nerva. La corona es para quien más puntos lleva. Después se puede seguir dando vueltas por el pueblo.
- **Compensar distancias** (activado): las salidas están a 20,5, 20,8, 22,1 y 24,7 km de juego. El tiempo del coche avanza en proporción, hasta un 20 % más, para quien sale más lejos. Se apaga en la sala.
- **Igualar motores** (apagado): misma relación entre peso y potencia.
- Se sale con medio depósito: hay que repostar al menos una vez. Sin gasolina se avanza a paso de persona o se llama a la grúa, que deja un 8 %.
- Ciclo de 6 minutos: 3 de día y 3 de noche, con tres chaparrones. Lo marca el reloj de la carrera, igual para todos.
- Pitar a menos de 34 m: enano 50, policía 100, policía de la Venta del Alto 250. Seguidos en menos de 14 s multiplican hasta por cinco. Atropellar resta 100; el enano sale volando y no le pasa nada.
- Rivales de la máquina: ajustan su ritmo al del jugador, hasta un 24 % más rápido si van lejos y un 40 % más lento si se escapan. Cada uno busca ir algo por delante o por detrás.
- Derrape: al sostenerlo se carga un tirón y da puntos.

## Objetos

Milano real (empuje), vaca retinta y platanito (se dejan detrás), manzanita (persigue), naranjas (tres), aceite (charco), albero (ciega a los de delante, 600 m), abanico (para un golpe), toro bravo (corre por la carretera hacia Nerva) y garrafa (un cuarto de depósito). Quien va detrás tiene más opciones de milano, toro y manzana.

## Archivos

- `js/juego.js`: bucle, reglas, cámara, mandos y pantallas. `js/mapa.js`: carreteras y consultas. `js/mundo.js`: dibujo por parcelas. `js/piezas.js`: figuras. `js/coche.js`: física, modelo y tuneo. `js/cielo.js`: hora y tiempo. `js/sonido.js`: sonido sintetizado. `js/red.js`: partida en línea.
- `fuente/`: generadores del mapa y de los modelos. No los usa la página.

## Mandos

Móvil: volante arrastrando el pulgar izquierdo, flechas o inclinación; acelerador opcionalmente automático. Teclado: flechas o WASD, espacio (freno de mano), E (objeto), H (claxon), C (cámara), R (grúa), M (mapa). También mando de consola.
