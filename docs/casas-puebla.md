# Casas de La Puebla, una a una

Cada fachada de las calles de los circuitos tiene su línea en `fuente/calles/*.txt`. Con eso y la planta y la altura reales (Catastro y LiDAR), el juego levanta la casa. Pedido por Salvador el 1/1/2027: «texturas a tope», los edificios y los bares.

## Cambiar una casa

1. Buscar su línea. La clave es el centro de la casa en metros del mapa: `x = (longitud + 6.0635) * 88600`, `z = (37.2665 - latitud) * 110990`.
2. Cambiarla y ejecutar `node fuente/calles.mjs`, que junta todo en `js/casas-puebla.js`.
3. Subir `C` en `sw.js`.

## La línea

`x,z | muro | zócalo | recercado | bajo | plantas de arriba | remate | rótulo`

- **Muro:** `w` blanco, `c` crema, `b` ladrillo crema, `l` ladrillo rojo, `k` ladrillo pintado de blanco, `q` desconchado, `H` cemento… o `#color`. Con `+` van las pilastras; con `/`, arriba y abajo distintos.
- **Zócalo y recercado:** letras en `ZOC` y `MAR`, al principio de `js/casas.js`, o `#color`. Sin zócalo, `-`; sin recercado, `0`.
- **Bajo**, de izquierda a derecha mirando la casa: `v` y `w` ventanas con reja, `V` y `W` hasta casi el suelo, `n` sin reja, `p` puerta, `P` doble, `h` y `H` cancela, `g` y `G` cochera, `K` cierre metálico, `E` escaparate, `x` hueco ciego. Un número detrás es el color; `^`, con toldo.
- **Arriba:** `b` balcón, `B` balcón ancho, `C` cierro, `v` y `n` ventanas; entre paréntesis, los que comparten balcón. Cada planta, separada por `/`.
- **Remate:** `m` cornisa, `l` ladrillo, `t` teja, `A` almenas; y al final `R` baranda de hierro o `B` balaustrada.
- **Rótulo:** `TEXTO@fondo,letra`. Solo el nombre en letra corriente, sin logotipos.

Las casas sin línea toman la de otra del mismo porte; las hileras del Cerro, Trajano y Velázquez tienen sus modelos en `BARRIO` (`js/casas.js`).

## Cómo se dibuja (`js/muros.js`)

- Una malla por media parcela y dos materiales: paredes y huecos por un lado, y rejas y barandas por otro.
- Las paredes llevan la foto a tamaño real, en metros: un ladrillo mide lo que mide.
- Cada ventana es un rectángulo liso. El sombreado calcula el fondo, las jambas y la persiana, así que parece metida en el muro sin gastar triángulos.
- Más allá de 120 m no se dibujan rejas ni molduras.
- `js/obra.js`: pretil de Betis, muretes rojos, torres de La Pasarela y mesas de los bares.
- `js/lugares.js`: La Pasarela, la carpa de rayas, el pabellón, la churrería y la terraza de la cafetería.

## Normas

- Ni números de portal ni nada que señale quién vive en cada casa.
- Street View, solo para mirar. Las texturas son de Poly Haven o dibujo propio.
- Las casas que Google muestra difuminadas se dejan sin describir.
- Los bares son los que se ven en la calle; si alguno ha cerrado o cambiado, se corrige su línea.
