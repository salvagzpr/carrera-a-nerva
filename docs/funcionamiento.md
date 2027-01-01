# Funcionamiento

## Reglas

- Gana quien antes llega a la calle Pizarro de Nerva. La corona es para quien más puntos lleva. Después se puede seguir dando vueltas por el pueblo.
- **Compensar distancias** (activado): las salidas están a 7,6, 7,6, 7,7, 8,2 y 9,1 km de juego. El tiempo del coche avanza en proporción, hasta un 25 % más, para quien sale más lejos. Se apaga en la sala.
- **Igualar motores** (apagado): misma relación entre peso y potencia.
- Se sale con un tercio del depósito: casi siempre toca una parada corta, de unos tres segundos. Sin gasolina se avanza a paso de persona o se llama a la grúa, que deja un 8 %.
- Ciclo de 6 minutos: 3 de día y 3 de noche, con tres chaparrones. Lo marca el reloj de la carrera, igual para todos.
- Pitar a menos de 34 m: gato 50, policía 100, policía de la Venta del Alto 250. Seguidos en menos de 14 s multiplican hasta por cinco. Atropellar resta 100; el gato sale por los aires y no le pasa nada. Un siniestro también resta 100 (`docs/siniestros.md`).
- Rivales de la máquina: ajustan su ritmo al del jugador, hasta un 24 % más rápido si van lejos y un 40 % más lento si se escapan. Cada uno busca ir algo por delante o por detrás.
- Derrape: al sostenerlo se carga un tirón y da puntos.
- **Gasolinera:** todo a 0,05 €/l. Los litros salen del depósito real de cada modelo (`dep` en `js/coche.js`) y el importe se ve al repostar y al terminar.
- **Flecha:** sale a más de 11 m del asfalto o al ir al revés, tras un segundo.

- **Policía y ladrones:** otro modo, con sus propias reglas (`docs/policia-y-ladrones.md`).

## Objetos

Milano real (empuje), vaca retinta y platanito (se dejan detrás), manzanita (persigue), naranjas (tres), aceite (charco), albero (ciega a los de delante, 600 m), abanico (para un golpe), toro bravo (corre por la carretera hacia Nerva) y garrafa (un cuarto de depósito). Quien va detrás tiene más opciones de milano, toro y manzana.

- **Dados:** al cogerlos se rompen y sale el objeto con su nombre en una etiqueta pequeña, en la esquina superior izquierda; la explicación, solo la primera vez. En el centro tapaba la carretera: pedido por Salvador el 31/12/2026. Avisos nuevos, siempre en un borde. Con uno en la mano, el siguiente queda en reserva.
- **Milano:** además, durante el empujón no frena el campo.
- Prueba: `python3 pruebas/objetos.py`.

## Archivos

- `js/juego.js`: bucle, reglas, cámara, mandos y pantallas. `js/mapa.js`: carreteras y consultas. `js/mundo.js`: dibujo por parcelas. `js/frentes.js`: fachadas de las calles a tamaño real. `js/piezas.js`: figuras. `js/coche.js`: física, modelo y tuneo. `js/cielo.js`: hora y tiempo. `js/sonido.js`: sonido sintetizado. `js/red.js`: partida en línea. `js/texturas.js`: carga de las fotos. `js/musica.js`: SoundCloud. `js/copiloto.js`: voz. `js/caza.js`: policía y ladrones.
- `fuente/`: generadores del mapa y de los modelos. No los usa la página.

## Mandos

Móvil: volante fijo o libre, flechas o inclinación; palanca o pedales; acelerador opcionalmente automático. Detalle en `docs/conduccion.md`. Teclado: flechas o WASD, espacio (freno de mano), E (objeto), H (claxon), C (cámara), R (grúa), M (mapa), Q (mirar atrás). También mando de consola.
