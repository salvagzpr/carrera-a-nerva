# Mapa

`python3 fuente/mapa.py CARPETA_DATOS datos` convierte los datos en `datos/mapa.json` y `datos/suelo.bin`. Necesita numpy, scipy y shapely.

- **Origen:** consulta a Overpass (OpenStreetMap) del 31/12/2026 en el recuadro 37,24-37,76 N y 6,66-5,88 O, y relieve de Terrain Tiles. Los datos en bruto no se guardan aquí.
- **Selección:** las mejores rutas desde las cinco calles, variantes por la N-630, la A-49 con Berrocal y Aznalcóllar, 300 m de calles en cada salida, y Nerva entera (1,15 km de radio).
- **Escala:** 0,096 en general. Se amplía de forma gradual hasta cerca de 0,65 en Nerva (radio de 1 km), 0,63 en las salidas (470 m) y 0,50 en la Venta del Alto. Altura: 0,235. Además, a tamaño real en unos 60 m alrededor de la meta y de cada salida (los dos últimos grupos de `CEN`).
- **Curvas:** suavizadas, porque al reducir la escala saldrían a paso de peatón. En Nerva y en las salidas casi no se tocan.
- **Cruces:** todo a nivel, sin puentes ni pasos elevados. Las autovías se dibujan con una sola calzada.
- **Glorietas:** se rehacen como anillos. La de la Venta del Alto es la de la N-630 con la N-433, con radio de 24 m.
- **Meta:** calle Pizarro de Nerva, situada con el catastro. La calle se parte en ese punto.
- **Edificios reales:** 4.238, con su planta. Alrededor de las salidas y de la meta, del Catastro, con sus alturas; más lejos, de OpenStreetMap. Además, 1.372 árboles, 207 zonas verdes y 268 rótulos de comercios. Fuera de ahí, las casas se inventan a lo largo de las calles. Ayuntamiento, parroquia, plaza de toros, museo, malacates y campo de fútbol están en su sitio, con forma aproximada.
- **Catastro:** `catastro.txt`, una línea por parte de edificio: `parcela|alturas|coordenadas` en decímetros UTM 29N respecto al centro `ZC`. Se descarga de `ovc.catastro.meh.es/INSPIRE/wfsBU.aspx` (`BU.BUILDINGPART`) desde una pestaña de la web del Catastro: el servicio no responde fuera del navegador.
- **Paredes:** cada una lleva un código: 0 medianera, 1 a la calle, 2 lateral o patio, 3 medianera tapada, que no se dibuja.
- **Gasolineras:** 21 reales, y las demás añadidas para que no haya más de 2,8 km de juego sin una.
- **Barrancos:** rejilla `BZ` al final de `suelo.bin`, de −1 (cae) a 1 (sube), entre El Castillo de las Guardas y Nerva. Por encima de 0,2 en valor absoluto se considera sierra.
- **Salida nueva:** `python3 fuente/une_salida.py osm.json vias.txt CLAVE X Y osm_nuevo.json`, y añadir la clave a `KS` en `mapa.py` y a `SALIDAS` en `js/juego.js`.
- **Mover una salida:** `python3 fuente/mueve_salida.py osm.json nuevo.json CLAVE CALLE X Y`, descargar el Catastro alrededor, cambiar `ZC` y revisar su entrada en `EJES`. Si Overpass falla, la API de OpenStreetMap (`api/0.6/map.json?bbox=`) responde desde el navegador.
