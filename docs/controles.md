# Controles

Rehechos el 1/1/2027, a petición de Salvador: había demasiadas opciones, se mezclaban entre sí y el derrape salía por dos sitios.

## La hoja

Botón «Controles» en la portada y en la pausa. Cuatro preguntas que no dependen unas de otras, así que vale cualquier combinación, y un dibujo que enseña lo que hace cada mano:

| Pregunta | Opciones |
|---|---|
| Derrapar con | La izquierda (de serie) o la derecha. **Nunca las dos** |
| Girar con | Volante, volante suelto, flechas o inclinar el móvil |
| Acelerar con | El pulgar o pedales |
| El coche gira | Suave, normal o rápido |

Aparte, conducción arcade o realista. La primera vez en cada móvil, la hoja sale sola antes de jugar.

## Cómo se derrapa

- **Con la izquierda:** sacar el pulgar del aro; con flechas, dos toques en menos de 320 ms; inclinando, 7 grados más allá del tope.
- **Con la derecha:** deslizar el pulgar 32 px a la izquierda sin soltar el gas. Queda armado y entra al girar; al volver el pulgar, el coche se endereza. Con pedales, sale un botón.
- En los dos casos, con gas y a más de 29 km/h.

## El pulgar derecho

- Apoyado en cualquier sitio de la derecha, acelera a fondo.
- Golpe hacia arriba (30 px en menos de 170 ms, más alto que ancho): lanza el objeto.
- 34 px hacia abajo: frena y da marcha atrás. Derrapando hacen falta 62, porque el pulgar, al ir a la izquierda, también baja.

## Código

- `js/controles.js`: textos, dibujo y sensibilidad (`SEN`: tope del volante, radio del aro, grados y rapidez de las flechas). El tamaño del aro sale de ahí: no hay que tocarlo en `estilo.css`.
- `js/juego.js`: `lectura()` y `montaMandos()`. `mando.fin` avisa a la física de que se ha soltado el derrape de la derecha.
- Con el dedo no se añade suavizado: antes había dos seguidos y se notaba retardo.
- Prueba: `python3 pruebas/mandos.py`.

## Quitado

- **Acelerar solo** y **palanca**, y el ajuste «Acelerador manual o solo»: el primero no gustó, y la palanca ya la cubre el pulgar con el derrape a la derecha. Quien tenía la palanca pasa al pulgar con derrape a la derecha; los demás, al volante.
