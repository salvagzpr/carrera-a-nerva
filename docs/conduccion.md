# Conducción

## Arcade y realista

- **Arcade (por defecto)**, pedido el 31/12/2026: la realista era difícil de manejar en el móvil. El coche gira a donde apunta el volante, sin subviraje ni trompos. El agarre es 1,85 veces el real y la fuerza del motor, 1,3.
- Agarre, peso, potencia, neumático, tierra y lluvia siguen contando: cada coche se lleva distinto.
- **Realista:** el modelo de dos ejes de antes, en Ajustes. Es una preferencia de cada uno, no de la sala.
- Los rivales de la máquina usan la arcade.
- Los choques se dejan sencillos a propósito, también pedido: parar y no atravesar.

## Derrape

- Se inicia con freno de mano y volante girado, a más de 29 km/h. Se mantiene con el gas; el volante abre o cierra el ángulo; al enderezar, vuelve solo.
- Antes casi ningún coche llegaba a derrapar: medido, de 6 a 12 grados. Ahora, unos 33.
- Al cargarse salen chispas, y al soltarlo da un tirón.

## Mandos táctiles

- **Volante fijo:** manda la distancia del dedo al centro del aro, con 24 px de margen al apoyar. El libre, que aparece bajo el dedo, sigue en Ajustes.
- **Derrape con el volante (de serie, sexta versión):** pedido por Salvador: derrapar mientras se gira y se acelera, sin mover el pulgar del gas. El volante llega a tope a 58 px del centro; a 76 px, el borde del aro, da el tirón del freno de mano solo hasta que el coche cruza. Desde ahí mandan el gas y el volante, y sale al enderezar. Solo entra con gas, sin freno y a más de 29 km/h: en las esquinas lentas se puede girar a tope sin que frene. Con flechas, dos toques en menos de 320 ms; inclinando, más de 31 grados. **El radio del aro en `estilo.css` y el límite en `js/juego.js` van a la par.**
- **Pulgar (de serie, `aj.v=3`):** apoyar en la mitad derecha acelera a fondo; 30 px hacia arriba en menos de 170 ms lanza; 34 px hacia abajo frena y da marcha atrás.
- **Acelera solo (fue el de serie unas horas; no gustó y queda en Ajustes):** soltar el pulgar del gas para derrapar o lanzar cansaba. El coche acelera solo y toda la mitad derecha es del pulgar: mantener arma el derrape, que entra al girar; un toque de menos de 230 ms usa el objeto; bajar 34 px frena y da marcha atrás. Sin objeto no se espera al toque y el derrape se arma al momento. En la cuenta atrás, pulsar cuenta como pisar el gas. 
- **Golpe hacia arriba en la palanca:** 42 px en menos de 170 ms lanza el objeto sin soltar el gas.
- **Palanca:** el punto medio sigue al dedo, así que basta deslizar unos 30 px para pasar de acelerar a frenar. Los pedales separados siguen en Ajustes.
- **Derrape en la palanca**, sin botón, pedido por Salvador el 31/12/2026 para ver más pantalla: acelerando, 32 px a la izquierda lo activa y volver 40 lo suelta. Mientras dura, el gas queda a fondo. El botón solo sale con los pedales en botones.
- Con el dedo no se añade suavizado: antes había dos seguidos y se notaba retardo.

## Pasos de física

- Cada imagen se reparte en pasos iguales, sin resto. El resto que quedaba antes hacía temblar la imagen aunque el móvil fuera bien.
- Los choques se miran cada 30 cm de recorrido. Antes, una vez por imagen: con tirones, el coche atravesaba paredes de 30 cm.
- Troncos y postes chocan con la caja entera del coche; antes, con tres círculos que dejaban huecos.

## Suelo

- `suelo()` y `malla()` en `js/mapa.js` son la única altura válida para apoyar algo: la misma malla que se dibuja. **No usar `alto()` para eso.**
- Antes la física usaba la fórmula y el dibujo la malla: en el campo, el coche iba en el aire el 14,7 % del tiempo y llegaba a hundirse metros. Ahora, 1,1 % y menos de 17 cm en el 99 % de los casos.
