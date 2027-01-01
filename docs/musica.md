# Música

- Su autor da permiso para usarla y también otras sesiones suyas publicadas, según Salvador (1/1/2027). En los créditos: «Esta sesión es Intertidal, de P. Morales», con enlace a su página.
- Sesión «Intertidal», de P. Morales (61 min 40 s), con el reproductor oficial de SoundCloud. Necesita red; sin ella, el juego sigue igual y sin música.
- **Portada:** desde 9:57. **Al declarar ganador:** desde 47:30. Elegidos por la lista de temas, **sin haberlos oído**.
- **Cambiarlos:** `MOMENTOS` en `js/musica.js` (`s`, segundo de inicio; `v`, volumen de 0 a 100).
- Empieza con el primer toque: los navegadores no dejan sonar nada antes.
- **El reproductor va escondido** desde la v29, a petición de Salvador: ocupaba pantalla. El nombre de la sesión, el autor y su enlace están en Ajustes.
- **iPhone:** la página no puede arrancar un reproductor ajeno. Si a los 4,5 s no suena, el reproductor aparece en Ajustes para pulsarlo una vez. La solución buena es tener el archivo con permiso del autor: sonaría en todos, sin reproductor y sin red.
- Comprobada en Chrome, en la página publicada, el 31/12/2026: la de la portada suena. La del final, sin comprobar.
- Se apaga en Ajustes, sin quitar los demás sonidos.

## A la vez en toda la sala

- Todos calculan el mismo segundo de la sesión: en la sala, el tiempo desde que la abrió quien organiza; en la llegada, el tiempo desde que cruzó el primero.
- La diferencia entre relojes es la misma que usan las posiciones (`docs/red.md`).
- Cada móvil compara lo que suena con lo que toca y salta si se aparta. Aprende lo que tarda su propio reproductor.
- Probado con un reproductor simulado, dos páginas, 7,3 s de diferencia entre relojes y retardos de 0,3 y 1,1 s: quedan a 0,07 s. **Sin probar con SoundCloud real en varios móviles.**

## Sonido del juego

- Se reactiva en cualquier pulsación, no solo en la primera: llamadas, pantalla apagada y otras aplicaciones lo cortan.
- `navigator.audioSession.type='playback'`: sin eso, el interruptor de silencio del iPhone apaga los motores.
- Si el hilo de sonido no da señal en unos segundos, se pasa al motor sencillo. Un cálculo no numérico reinicia el motor: antes habría dejado mudo todo.
- «Probar sonido», en Ajustes, dice si está bloqueado, si el motor da señal y si la música suena.
