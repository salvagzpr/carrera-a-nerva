# Mapa

`python3 fuente/mapa.py CARPETA_DATOS datos` convierte los datos en `datos/mapa.json` y `datos/suelo.bin`. Necesita numpy, scipy y shapely.

- **Origen:** consulta a Overpass (OpenStreetMap) del 31/12/2026 en el recuadro 37,24-37,76 N y 6,66-5,88 O, y relieve de Terrain Tiles. Los datos en bruto no se guardan aquí.
- **Selección:** las mejores rutas desde las cinco calles, variantes por la N-630, la A-49 con Berrocal y Aznalcóllar, 300 m de calles en cada salida, y Nerva entera (1,15 km de radio).
- **Escala:** 0,096 en general. Se amplía de forma gradual hasta cerca de 0,65 en Nerva (radio de 1 km), 0,63 en las salidas (470 m) y 0,50 en la Venta del Alto. Altura: 0,235.
- **Curvas:** suavizadas, porque al reducir la escala saldrían a paso de peatón. En Nerva y en las salidas casi no se tocan.
- **Cruces:** todo a nivel, sin puentes ni pasos elevados. Las autovías se dibujan con una sola calzada.
- **Glorietas:** se rehacen como anillos. La de la Venta del Alto es la de la N-630 con la N-433, con radio de 24 m.
- **Meta:** calle Pizarro de Nerva, situada con el catastro. La calle se parte en ese punto.
- **Edificios reales:** 1.516, con su planta, en las cinco salidas y Nerva; además 1.381 árboles, 211 zonas verdes y 261 rótulos de comercios. Fachadas y alturas que el mapa no trae son inventadas. Fuera de ahí, las casas se inventan a lo largo de las calles. Ayuntamiento, parroquia, plaza de toros, museo, malacates y campo de fútbol están en su sitio, con forma aproximada.
- **Gasolineras:** 21 reales, y las demás añadidas para que no haya más de 2,8 km de juego sin una.
- **Barrancos:** rejilla `BZ` al final de `suelo.bin`, de −1 (cae) a 1 (sube), entre El Castillo de las Guardas y Nerva. Por encima de 0,2 en valor absoluto se considera sierra.
- **Salida nueva:** `python3 fuente/une_salida.py osm.json vias.txt CLAVE X Y osm_nuevo.json`, y añadir la clave a `KS` en `mapa.py` y a `SALIDAS` en `js/juego.js`.
