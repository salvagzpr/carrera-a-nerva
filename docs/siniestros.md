# Golpes, siniestros y precipicios

- **Golpe:** se reparte en el punto de contacto, con rozamiento y giro (`choca()` en `js/coche.js`). Rozar un muro frena y desvía; darle de frente para el coche.
- **Muerte:** por encima de 15,5 m/s de golpe (`MATA`), al caer desde una altura que dé más de 10,5 m/s de bajada o al despeñarse más de 7 m por un barranco; en la caída, el coche vuelca. De frente contra un muro, 50 km/h no mata y 90 sí; rozándolo a 90 tampoco.
- **Después:** 3,6 s fuera (`SIN`), 100 puntos menos y se reaparece en la carretera, donde fue. Durante 2,6 s se atraviesa a los demás, para no encadenar golpes.
- **Barrancos:** entre El Castillo de las Guardas y Nerva. Tienen quitamiedos, que ceden si se les da fuerte.
- **Atajos:** no pueden cruzar un barranco ni un edificio; lo comprueba `pruebas/geometria.mjs`.
- Prueba: `node pruebas/fisica.mjs`.
