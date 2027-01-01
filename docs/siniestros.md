# Golpes, siniestros y precipicios

- **Golpe:** se reparte en el punto de contacto, con rozamiento y giro (`choca()` en `js/coche.js`). Rozar un muro frena y desvía; darle de frente para el coche.
- **Muerte:** por encima de 26 m/s de golpe (`MATA`), al caer desde una altura que dé más de 15 m/s de bajada o al despeñarse más de 10 m por un barranco (antes, 15,5, 10,5 y 7; se subió el 31/12/2026 porque se moría con demasiada facilidad); en la caída, el coche vuelca. De frente contra un muro, 90 km/h no mata y 100 sí.
- **Después:** 3,6 s fuera (`SIN`), 100 puntos menos y se reaparece en la carretera, donde fue. Durante 2,6 s se atraviesa a los demás, para no encadenar golpes.
- **Barrancos:** entre El Castillo de las Guardas y Nerva. Tienen quitamiedos, que ceden a más de 47 km/h de frente (antes, 29).
- **Atajos:** no pueden cruzar un barranco ni un edificio; lo comprueba `pruebas/geometria.mjs`.
- Prueba: `node pruebas/fisica.mjs`.

## Al borde de la carretera

Hasta la v28, los hitos se atravesaban sin más y la punta de un quitamiedos, justo después, destrozaba el coche. Ahora responde siempre igual:

- **Hitos:** salen despedidos y casi no frenan.
- **Farolas, postes y señales:** a más de 29 km/h se tumban; quitan un 12 % de velocidad.
- **Quitamiedos y barandas:** por la punta desvían hacia un lado. Paran el coche, pero no lo destrozan.
- **Arbolillos de acera:** paran sin destrozar. Árboles grandes, casas y muros siguen matando por encima de 94 km/h.
- **Platanito:** el coche colea un segundo, unos 50 grados a cada lado, sin salirse de su camino, y pierde un 18 % de velocidad. Antes se quedaba en la mitad y giraba hasta pararse.
- Código: `tumba()` en `js/mundo.js`, `arrolla()` en `js/juego.js` y `tope` en `choca()`. Prueba: `python3 pruebas/tumba.py`.
