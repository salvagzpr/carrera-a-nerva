# La Puebla: de dónde sale cada dato

## Fuentes

| Dato | Fuente | Para qué |
|---|---|---|
| Relieve de 50 cm | MDT50cm, 3.ª cobertura, IGN | Terreno del pueblo cada 2 m |
| Nube LiDAR de 5 puntos/m² | PNOA-LiDAR 3.ª cobertura, vuelo de 2024, IGN | Cubiertas, árboles, coches y color del suelo |
| Relieve de 5 m | MDT05, IGN | Donde no llegan los otros dos |
| Ortofoto a 4 m | PNOA máxima actualidad, IGN | Color del campo lejano |
| Calles, comercios y muros | OpenStreetMap | Trazado y rótulos |
| Planta y número de plantas | Catastro, INSPIRE | Edificios del pueblo |

Salvador pidió el MDT01 o el MDT02; se usa el de 50 cm, que es más fino.

## Qué da la nube

- 7.045 edificios con su cota y su cubierta (las manzanas con patio, partidas, y fuera los que no tienen tejado en la nube, como un parque que salía de nave): 1.033 a una o dos aguas y el resto azoteas, con su color. Antes se ponía teja al azar al 80 %: en La Puebla mandan las azoteas pintadas de rojo.
- 116 edificios del Catastro no tienen ni un punto de tejado: se quitan.
- 279 casas y naves junto a la carretera, con la planta sacada de la propia nube.
- 22.074 árboles, uno a uno, con altura y copa. La especie se deduce de la forma y el color.
- 4.143 coches aparcados el día del vuelo; se ponen los que caben sin estorbar. Solo sitio, tamaño y color aproximado: ninguna matrícula ni nada que señale de quién son.
- 60 pasos de cebra, detectados por el brillo de las bandas.
- El suelo sin casas, copas ni coches; los huecos se rellenan con lo de alrededor y las sombras del vuelo se aclaran.

## Regenerarlo

La carpeta de datos no se sube: pesa unos 4 GB con las hojas del CNIG.

1. `python3 fuente/lee_laz.py LAZ CARPETA`
2. `DATOS=CARPETA python3 fuente/ras.py pueblo -1260 1010 -1010 1080 0.5 HOJAS` y `… recta -7500 -1160 150 4150 1 HOJAS`
3. `DATOS=CARPETA python3 fuente/terreno.py`
4. `python3 fuente/pueblo.py CARPETA datos` (dos minutos y medio)
5. `node fuente/saltos-pueblo.mjs && node pruebas/saltos.mjs puebla --quita && node pruebas/puebla.mjs`

Hojas de 1 km: pueblo, 759 a 761 × 4128 a 4130; carretera, 753 a 758 × 4125 a 4128. La carpeta lleva además `osm.json`, `osm2.json` y `osm3.json` (pueblo, carretera y venta), `catastro.txt`, `mdt25.json` y `pnoa.jpg`.

## Decisiones

- **Relieve como texto** (`puebla-suelo.txt`): GitHub Pages lo sirve comprimido, menos de 1 MB, y el juego no necesita descomprimir nada.
- **Calzada nivelada a lo ancho y con el 15 % de cuesta como tope**, salvo que las dos puntas exijan más. En la bajada de Betis el modelo da el suelo de debajo de la pasarela y salía un escalón del 31 %.
- **Anchura de cada calle:** el hueco que dejan las fachadas, menos la acera. En los circuitos, 5 m como mínimo.
- **Río:** lo que el modelo da a ras de agua, porque en OpenStreetMap la orilla viene partida.
- **Coches lejanos de seis cajas:** los normales sumaban 600.000 triángulos.
- **Color de las calzadas casi sin tinte:** va cuantizado y salían calles moradas.
- **`datos/puebla.bin`** era el relieve de la primera versión del mapa: ya no se usa.
