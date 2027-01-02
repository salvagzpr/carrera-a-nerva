# Calidad «Ultra»: el revelado

`js/revelado.js`, desde la versión 34. Pedido por Salvador el 2/1/2027: más realismo, «algo épico», como los juegos hechos con Claude que se ven en YouTube.

La escena se dibuja primero en una imagen de alto rango y de ahí salen, por orden:

1. **Sombra de contacto:** se oscurece donde una cosa toca a otra (ruedas y suelo, cornisa y pared). Radio de metro y medio; a más de 140 m no se mira.
2. **Halo** de lo que deslumbra: sol, faros, farolas.
3. **Rayos de sol:** cada punto mira hacia el sol y cuenta cuánto cielo ve por el camino. Con el sol bajo mandan; a mediodía casi no se notan, y nublado o de noche no hay.
4. **Barrido:** lo que pasa deprisa por delante se corre en el sentido de la marcha. El coche propio, no. Solo a más de 25 km/h.
5. Enfoque suave, viñeta y grano.

## Cuándo entra

- Ajustes, calidad «Ultra».
- En automático, sola, si en un ordenador cada imagen tarda menos de 4,5 ms; si luego no da, se quita.
- En el móvil, solo a mano: calienta.
- Con pantalla partida, nunca.

## Lo que costó

- **Rayas verticales en el suelo:** a media resolución, el centro de cada punto cae justo entre dos de la imagen grande, y el redondeo lo mandaba a uno o a otro. Se aparta un cuarto de punto.
- **La cámara va descentrada**, para que el coche quede abajo. Hay que leer la proyección entera (`uO`), no solo el ángulo: sin eso, todo el barrido salía hacia arriba.
- **Coordenadas de kilómetros:** la cuenta de la vista anterior se hace en el procesador; en la gráfica se queda sin decimales.

**Sin medir:** en una tarjeta gráfica de verdad y en móviles.
