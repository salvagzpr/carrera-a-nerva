# La Puebla del Río: segundo mapa

El pueblo entero a tamaño real, con carreras por vueltas. Pedido por Salvador el 31/12/2026: «modelo full realista de La Puebla del Río, rollo segundo mapa, carreras por el pueblo».

## Cómo se elige

- Pestañas «A Nerva» y «La Puebla» en la portada. Se guarda en `nerva-mapa` y la página se recarga: los dos mapas a la vez no caben bien en la memoria de un móvil.
- En una sala manda el mapa de quien organiza. Quien entra con el otro recarga solo y vuelve a la sala (`cambiaMapa` y el principio de `oye`, en `js/juego.js`). El enlace ya lleva `&mapa=puebla`.

## Circuitos

Están en `fuente/circuitos-puebla.json`, como puntos de paso; el programa busca las calles entre ellos.

- Casco antiguo, 1,4 km: Larga, Huerta, Colón, Blas Infante, Betis, Palmillas y La Santa María.
- La Vega, 1,3 km: La Barqueta, Trabajadores, Pozo Concejo, Blanca Paloma, Arboleda y Gañanes.
- El Cerro, 3,3 km: Practicante, San Román, Al-Mutámid, Tartesos y Cerro Cantares.
- Vuelta al pueblo, 2,9 km: Practicante, Larga, Huerta, La Barqueta y Pozo Concejo.

El sentido de las calles es el del circuito, no siempre el del tráfico real.

## De dónde sale

`python3 fuente/pueblo.py CARPETA datos` → `datos/puebla.json` y `datos/puebla.bin`. La carpeta de datos no se sube. Contiene:

- `osm.json`: calles, árboles uno a uno, comercios, parques y muros de OpenStreetMap.
- `catastro.txt`: 6.941 volúmenes de edificio del Catastro, con su planta y sus alturas. Se descarta todo lo que no es forma.
- `mdt.json`: relieve del IGN de 5 m, promediado a 10. El pueblo va de unos 1 a 40 m de altura, sin exagerar.

Decisiones:

- **Anchura de cada calle:** el hueco que dejan las fachadas, menos la acera. En los circuitos, 5 m como mínimo; donde faltaba, se recorta la fachada unos decímetros.
- **Calzada nivelada a lo ancho:** el modelo del terreno mete la cornisa del río en la calle Betis y el coche iba ladeado.
- **Río:** lo que el modelo del terreno da a ras de agua, porque en OpenStreetMap la orilla viene partida.
- **Inventado:** la arboleda entre la cornisa y el agua, los coches aparcados y el reparto de colores de las fachadas. En Gañanes, las fachadas dibujadas para el otro mapa.
- **Mirado en la calle:** adoquín en Larga, Blas Infante, Guadalquivir y Palmillas; naranjos en Larga; palmeras en Practicante y Pozo Concejo; faroles de fundición en el casco; barandilla en Betis (`pueblo()` en `js/frentes.js`).

## En el juego

- `ponCircuito`, `enCircuito` y `puntoC`, en `js/mapa.js`. La posición solo se busca cerca de donde se iba: atajar por otra calle no da metros.
- Las calles que salen del circuito se cortan con talanqueras y pacas, con público detrás (`MU.cierra`). Se rehacen al cambiar de circuito.
- Sin tráfico, gasolina, etapas ni policía en la Venta. Con cajas, gatos, saltos y placas.
- Saltos: `node fuente/saltos-pueblo.mjs` y después `node pruebas/saltos.mjs puebla --quita`. No se ponen donde otro circuito los encontraría del revés.

## Sin hacer

- La iglesia, la ermita y el ayuntamiento tienen su planta y su altura, no su dibujo.
- Los polígonos y Las Marismas no se han comparado con la calle.
- La presentación de los personajes no sale en este mapa.
