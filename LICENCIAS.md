# Licencias de terceros

## Mapa

`datos/mapa.json`, `datos/suelo.bin`, `datos/puebla.json`, `datos/puebla.bin` y `datos/puebla-suelo.txt` son una base de datos derivada de [OpenStreetMap](https://www.openstreetmap.org/copyright), © colaboradores de OpenStreetMap, y se ofrecen con la misma licencia: [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Se generan con `fuente/mapa.py` y `fuente/pueblo.py`.

La planta y las alturas de los edificios de las salidas, de Nerva y de La Puebla del Río proceden de los servicios INSPIRE de la [Dirección General del Catastro](https://www.catastro.hacienda.gob.es/webinspire/index.html), transformadas para el juego. El color, los huecos y los remates de las fachadas de La Puebla se han leído en las fotos de fachada de su sede electrónica (enero de 2027): es información transformada, y las fotos no se incluyen ni se publican. No tienen valor oficial.

El relieve de las salidas y de Nerva deriva del Modelo Digital del Terreno de 5 m del [Instituto Geográfico Nacional](https://www.ign.es) (CC BY 4.0, scne.es), transformado para el juego.

La Puebla del Río y su carretera, con relieve, cubiertas, árboles, coches aparcados y color del suelo (`datos/puebla-*.webp`), son obra derivada de MDT50cm-cob3 2022-2025, PNOA-LiDAR 3.ª cobertura 2024, MDT05 y PNOA máxima actualidad, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) scne.es, del Instituto Geográfico Nacional.

El relieve procede de [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/), de Mapzen y Tilezen, con los [créditos de sus fuentes](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).

## Coches

Versiones aligeradas de los modelos de [Garaje](https://github.com/salvagzpr/garaje):

- `modelos/406.glb`: derivado de [Peugeot 406 V6](https://sketchfab.com/3d-models/peugeot-406-v6-7cb921f0266d4a729e44ff69f7c0c730), de DR1KING100K, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- `modelos/p208.glb`: derivado de [Peugeot 208 3-Door 2012-2019](https://sketchfab.com/3d-models/peugeot-208-3-door-2012-2019-e564b1d9486d4c818b97b301303c08bf), de szymonpasterczyk, CC BY 4.0.
- `modelos/berlingo.glb`: derivado de [Peugeot Partner 2004](https://sketchfab.com/3d-models/peugeot-partner-2004-188d3703aa2c4f9087a9efb75396c3b9), de DR1KING100K, CC BY 4.0.
- `modelos/expert.glb` y `modelos/caddy.glb`: propios.

La licencia es la que declaran sus autores; no se ha comprobado que toda la obra sea suya. Las marcas son de sus titulares; este proyecto no tiene relación con ellos.

## Texturas

- Suelos, asfalto y fachadas (`texturas/suelos.webp`, `relieve.webp`): fotografías de [Poly Haven](https://polyhaven.com/license) y [ambientCG](https://docs.ambientcg.com/license/), CC0, recortadas e igualadas de color.
- Paredes de La Puebla (`texturas/muros.webp` y `piezas.webp`, con su relieve): fotografías de [Poly Haven](https://polyhaven.com/license), CC0: box_profile_metal_sheet, brown_floor_tiles, brown_planks_03, clay_roof_tiles_02, concrete_wall_008, coral_stone_wall, damaged_plaster, dark_wood, granite_tile_03, granular_concrete, large_red_bricks, marble_01, oak_veneer_01, painted_plaster_wall y patterned_clay_plaster. El ladrillo visto, los azulejos y las puertas, ventanas y rejas son dibujo propio.
- Ramas, hojas y cortezas (`texturas/hojas.webp`): de [EZ-Tree](https://github.com/dgreenheck/ez-tree), de Daniel Greenheck, MIT.

## Música

- «Intertidal», de P. Morales, con su permiso, se escucha desde [SoundCloud](https://soundcloud.com/user-823469233-535750242/intertidal) con su reproductor oficial. Todos los derechos son de su autor; el audio no está en este repositorio.

## Programas y letras

- [three.js](https://threejs.org) y [meshoptimizer](https://github.com/zeux/meshoptimizer), MIT. Texto en `vendor/LICENSE-three.txt`.
- [qrcode-generator](https://github.com/kazuhikoarase/qrcode-generator), de Kazuhiko Arase, MIT.
- Overpass y Alegreya SC, SIL Open Font License 1.1, tomadas de [Fontsource](https://fontsource.org).

Todo lo demás (figuras, sonidos y código) es propio.

## Voces

Las grabaciones de `voces/` son de un amigo de los autores, que ha dado permiso para usar su voz en este juego. **No se pueden reutilizar fuera de él.**
