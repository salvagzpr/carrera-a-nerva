# La luz del pueblo

Hecho el 1/1/2027, a petición de Salvador: que se parezca de verdad a su pueblo. `js/luz.js`.

## Qué fallaba

- Las sombras de las casas acababan a 26 m del coche. Más allá, todo al sol. (Desde la versión 35, la cercana llega a unos 55 m por delante en ordenador y 40 en el móvil: se adelanta hacia donde mira la cámara y avanza a saltos de un punto, para que los bordes no hormigueen.)
- Una calle de cuatro metros tenía la misma luz que la plaza.
- La chapa reflejaba un cielo inventado, sin casas.

## Cómo va ahora

1. **Al cargar** se dibuja un plano con la altura de cada edificio (Catastro y LiDAR) y se calcula, punto a punto, **cuánto cielo se ve**. De ahí salen las calles en penumbra, las esquinas oscuras y la base de las paredes.
2. **En carrera**, una ventana de 420 m alrededor del coche (300 en el móvil) calcula **hasta qué altura llega la sombra** de las casas, según el sol de ese momento. Se rehace por franjas, una en cada imagen, para no dar tirones.
3. **Cada material** lee las dos cosas en dos texturas. La luz del sol se corta donde hay sombra y la del cielo baja donde no se ve.
4. **Revelado:** la curva de cine de siempre, con algo más de contraste y de color, dentro del propio material. No hay una pasada final.
5. **Reflejos:** `texturas/calle.webp` es una vista redonda de la calle Larga del propio juego. Se refleja en la chapa y en los cristales.
6. **Asfalto:** a las grietas pintadas que ya tenía se suman otras calculadas en cada punto, que no se repiten, y parches.

## Por qué así

- **Sombras de todo el pueblo con el método normal:** habría que dibujar cada casa otra vez por imagen. Aquí es un dibujo de 512 puntos de lado.
- **Oscurecer con un efecto sobre la imagen final** (GTAO): descartado para el móvil, porque cuesta una pasada a pantalla completa y se ve ruido al moverse.
- Se suma a todos los materiales desde un solo sitio, sin tocar cada uno: `onBeforeCompile` se envuelve en `js/luz.js`.

## Límites

- Solo en los pueblos (`M.pueblo`). En el mapa de Nerva no hay plano de alturas: ahí solo cambian el revelado, los reflejos y el asfalto.
- Los árboles no cuentan para el cielo visible; su sombra sigue siendo la cercana.
- Se apaga con la imagen en «Baja», elegida a mano.
- **Medido el 1/1/2027** en el portátil de Salvador, con gráfica Intel UHD: dibujar con la luz nueva o sin ella tarda lo mismo (22,6 y 22,5 ms, con el ordenador cargado). La ventana entera de golpe costaba de 7 a 9 ms; por eso va en ocho franjas.
- **Sin medir en móviles.**

## Para mirar

`window.__HORA=20` antes de cargar deja fija la hora (segundos del ciclo de seis minutos).
## La noche (versión 37)

- **Las farolas alumbran.** Hasta entonces solo brillaban. Un mapa visto desde arriba, de 360 m de lado, guarda cuánto alumbran entre todas las de alrededor (`farolas()`, en `js/luz.js`). Cada material lo lee una vez, así que cuesta lo mismo con diez que con novecientas. Hacia dónde crece la luz en ese mapa dice de qué lado viene, y por eso se ilumina la cara buena de cada pared. Se rehace solo al cambiar de parcela.
- Donde no llega ninguna, en los pueblos queda un resplandor bajo.
- **Faros:** caen con la distancia. Antes quemaban las casas a 60 m y el suelo de delante quedaba a oscuras.
- **Al probar, no anular `ren.render` mientras se mueve el coche:** el mapa se dibuja en ese momento y se queda vacío.
