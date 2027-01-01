# Taller: tuneo y pegatinas

Rehecho el 1/1/2027: las opciones tapaban el coche.

## Vista

- Las opciones van en una franja abajo, por apartados. La cámara encuadra el coche **entero** en lo que queda libre, también con el móvil en vertical.
- Gira el coche, no la cámara: así no se cruza un naranjo por delante. Cada apartado enseña su parte, y con el dedo se gira del todo.
- En el taller siempre es de día.

## Pegatinas

- Se elige una, aparece en la chapa y se arrastra por el coche. Tocar una ya puesta la selecciona: más grande, más pequeña, girar, en los dos lados y quitar. Caben 14.
- El dorsal lleva el número que se quiera y «Tu texto», hasta 14 letras en seis colores.
- Se adaptan a la forma de la carrocería, pasan por debajo del retrovisor y se abollan con los golpes.
- Los demás jugadores las ven.
- **Paquetes:** Rally, Bricolaje, Súper de barrio, Del pueblo y Guasa: 53 en total.

## Marcas: por qué son inventadas

Salvador pidió pegatinas de supermercados y de una marca de herramientas. No se dibujan logotipos ni nombres de marcas reales: son marcas registradas y, en un juego que se quiere vender, serían el primer motivo de reclamación. En su lugar hay comercios inventados. Sus stickers de WhatsApp: solo los que sean suyos o de alguien que dé permiso, sin famosos, personajes ni logotipos.

## Puntos

- Los puntos de cada carrera terminada se suman en el móvil (`nerva-puntos`).
- `js/edicion.js`: con `VENTA=0`, la edición de los amigos, todo está abierto. Con `VENTA=1`, cada paquete se abre al llegar a sus puntos (`PAQUETES` en `js/pegatinas.js`: 0, 5.000, 12.000, 20.000 y 30.000).

## Código

- `js/taller.js`: panel, cámara y dedo. `js/pegatinas.js`: catálogo, dibujo y colocación.
- Para pegarlas se calcula una vez por modelo a qué distancia está la chapa en cada lado, en una rejilla de 2,5 cm. Todas las de un coche van en una sola malla y una sola textura.
- **Añadir una:** una línea en su paquete: `[clave, nombre, ancho/alto, metros, dibujo]`. La clave no se cambia nunca: está guardada en los móviles.
- Lo que llega de otros móviles pasa por `limpia()`.
