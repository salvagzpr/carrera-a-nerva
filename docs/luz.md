# La luz del pueblo

Hecho el 1/1/2027, a petición de Salvador: que se parezca de verdad a su pueblo. `js/luz.js`.

## Qué fallaba

- Las sombras de las casas acababan a 26 m del coche. Más allá, todo al sol.
- Una calle de cuatro metros tenía la misma luz que la plaza.
- La chapa reflejaba un cielo inventado, sin casas.

## Cómo va ahora

1. **Al cargar** se dibuja un plano con la altura de cada edificio (Catastro y LiDAR) y se calcula, punto a punto, **cuánto cielo se ve**. De ahí salen las calles en penumbra, las esquinas oscuras y la base de las paredes.
2. **En carrera**, una ventana de 420 m alrededor del coche (300 en el móvil) calcula **hasta qué altura llega la sombra** de las casas, según el sol de ese momento. Solo se rehace cuando el sol o el coche se han movido lo bastante.
3. **Cada material** lee las dos cosas en dos texturas. La luz del sol se corta donde hay sombra y la del cielo baja donde no se ve.
4. **Revelado:** la curva de cine de siempre, con algo más de contraste y de color, dentro del propio material. No hay una pasada final.
5. **Reflejos:** `texturas/calle.webp` es una vista redonda de la calle Larga del propio juego. Se refleja en la chapa y en los cristales.
6. **Asfalto:** grietas, parches y bordes gastados.

## Por qué así

- **Sombras de todo el pueblo con el método normal:** habría que dibujar cada casa otra vez por imagen. Aquí es un dibujo de 512 puntos de lado.
- **Oscurecer con un efecto sobre la imagen final** (GTAO): descartado para el móvil, porque cuesta una pasada a pantalla completa y se ve ruido al moverse.
- Se suma a todos los materiales desde un solo sitio, sin tocar cada uno: `onBeforeCompile` se envuelve en `js/luz.js`.

## Límites

- Solo en el casco de La Puebla. En el mapa de Nerva no hay plano de alturas: ahí solo cambian el revelado, los reflejos y el asfalto.
- Los árboles no cuentan para el cielo visible; su sombra sigue siendo la cercana.
- En el escalón más bajo de calidad se apaga.
- **Sin medir en móviles.**

## Para mirar

`window.__HORA=20` antes de cargar deja fija la hora (segundos del ciclo de seis minutos).
