# La Puebla del Río: segundo mapa

El pueblo entero a tamaño real, con carreras por vueltas, y la carretera hasta la Venta El Cruce. Pedido por Salvador el 31/12/2026. De dónde sale cada dato y cómo se regenera: `docs/puebla-datos.md`.

## Cómo se elige

- Pestañas «A Nerva» y «La Puebla» en la portada. Se guarda en `nerva-mapa` y la página se recarga: los dos mapas a la vez no caben bien en la memoria de un móvil.
- En una sala manda el mapa de quien organiza. Quien entra con el otro recarga solo y vuelve a la sala (`cambiaMapa` y el principio de `oye`, en `js/juego.js`). El enlace ya lleva `&mapa=puebla`.

## Circuitos

Están en `fuente/circuitos-puebla.json`, como puntos de paso; el programa busca las calles entre ellos.

- Casco antiguo, 1,4 km: Larga, Huerta, Colón, Blas Infante, Betis, Palmillas y La Santa María.
- La Vega, 1,3 km: La Barqueta, Trabajadores, Pozo Concejo, Blanca Paloma, Arboleda y Gañanes.
- El Cerro, 3,3 km: Practicante, San Román, Al-Mutámid, Tartesos y Cerro Cantares.
- Vuelta al pueblo, 2,9 km: Practicante, Larga, Huerta, La Barqueta y Pozo Concejo.
- La recta del Cruce, 8,7 km, abierto: de la avenida a la Venta El Cruce por la A-8050. Es la recta para acelerar que pidió Salvador.
- Del Cruce a la plaza, 9 km, abierto: la vuelta, con la meta delante del Ayuntamiento.

Los abiertos llevan `"ab":1`: una sola tirada, con sitio detrás de la salida para la parrilla y detrás de la meta para frenar. El sentido de las calles es el del circuito, no siempre el del tráfico real.

## En el juego

- `ponCircuito`, `enCircuito` y `puntoC`, en `js/mapa.js`. La posición solo se busca cerca de donde se iba: atajar por otra calle no da metros.
- Las calles que salen del circuito se cortan con talanqueras y pacas, con público detrás (`MU.cierra`). Se rehacen al cambiar de circuito.
- Sin tráfico, gasolina, etapas ni policía en la Venta del Alto. Con cajas, gatos, saltos y placas.
- Saltos: `node fuente/saltos-pueblo.mjs` y después `node pruebas/saltos.mjs puebla --quita`. No se ponen donde otro circuito los encontraría del revés. En la carretera de la Venta solo hay placas, y van por la derecha: quien viene de vuelta tiene las suyas en su carril.
- Relieve: `base()` usa la rejilla de 2 m en el pueblo y la de 8 fuera, con 14 m de paso de una a otra. La malla del suelo es más fina donde el terreno se quiebra (`divideP`), y las costuras entre parcelas de distinta finura se cosen (`cose`).
- Suelo: `visteFoto`, en `js/paisaje.js`. El color sale de la ortofoto y el grano, de las texturas de siempre.
- Casas: `js/muros.js`, con la descripción de cada una. Ver `docs/casas-puebla.md`. Sustituye a las fachadas pintadas en un lienzo, que siguen en Nerva; `casaP` y `casaC` ya no se usan en el pueblo.

## Mirado en la calle con Street View

Unas 60 vistas el 31/12/2026 y, el 1/1/2027, todas las calles de los circuitos, fachada por fachada. Solo se ha mirado: ni una imagen ni una textura salen de ahí.

- Fachadas: blanco y crema casi a partes iguales, recercados de albero o de ladrillo, zócalos de granito, terrazo o barro, rejas grandes y cocheras. Barandilla de forja o balaustrada sobre el pretil. Muchas medianeras de ladrillo sin enfoscar.
- Cerro Cantares y Esparragueros: hileras blancas con albero o ladrillo. Trajano, Séneca y Alfonso X: cada casa de un color, con cancela negra.
- Suelo: adoquín en Larga, Blas Infante, Guadalquivir y Palmillas; acera de cuadros rojos y crema en Practicante y Pozo Concejo; losa gris en las demás.
- Betis y el Rincón: barandilla de hierro, faroles de fundición y la arboleda debajo.
- Modelados aparte (`PUEBLA`, en `js/lugares.js`): la parroquia de la Granada, con su torre y su reloj; la ermita de San Sebastián; el Ayuntamiento; la Torre de la Guardia; el embarcadero, y la Venta El Cruce, con su terraza, su carpa y los tocones quemados.
- La Pasarela (puente azul con torres de ladrillo), el pretil de ladrillo y hierro de Betis, los muretes rojos con macetones de Practicante, la carpa de rayas y el pabellón de tubo rojo de Isla Mayor.
- A-8050: quitamiedos corrido, postes de madera, eucaliptos y arrozal.

## Sin hacer

- Calles por las que no se corre: sus casas se parecen a las de al lado, pero no son las suyas.
- En Trajano, Velázquez y Cerro Cantares se ha mirado una de cada cinco casas; el resto sigue el modelo de la hilera.
- Capilla del Corpus Christi, San Juan Bautista y colegios: planta, altura y color, sin dibujo propio.
- La especie de cada árbol es aproximada.
- La presentación de los personajes no sale en este mapa.
