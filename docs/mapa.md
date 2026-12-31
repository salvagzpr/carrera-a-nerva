# Mapa

`python3 fuente/mapa.py CARPETA_DATOS datos` convierte los datos en `datos/mapa.json` y `datos/suelo.bin`. Necesita numpy, scipy y shapely.

- **Origen:** consulta a Overpass (OpenStreetMap) del 31/12/2026 en el recuadro 37,24-37,76 N y 6,66-5,88 O, y relieve de Terrain Tiles. Los datos en bruto no se guardan aquí.
- **Selección:** las mejores rutas desde las cuatro calles, variantes por la N-630, la A-49 con Berrocal y Aznalcóllar, 300 m de calles en cada salida, y Nerva entera (1,15 km de radio).
- **Escala:** 0,095 en general (77 km reales son 7,5 de juego). Se amplía de forma gradual hasta 0,74 en Nerva, 0,60 en la Venta del Alto y 0,52 en las salidas. Altura: 0,235.
- **Curvas:** suavizadas, porque al reducir la escala saldrían a paso de peatón. En Nerva y en las salidas casi no se tocan.
- **Cruces:** todo a nivel, sin puentes ni pasos elevados. Las autovías se dibujan con una sola calzada.
- **Glorietas:** se rehacen como anillos. La de la Venta del Alto es la de la N-630 con la N-433, con radio de 24 m.
- **Casas:** parte de las de Nerva con su planta real; el resto se inventa a lo largo de las calles. Ayuntamiento, parroquia, plaza de toros, museo, malacates y campo de fútbol están en su sitio, con forma aproximada.
- **Gasolineras:** 21 reales, y las demás añadidas para que no haya más de 2,8 km de juego sin una.
