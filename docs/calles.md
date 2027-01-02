# Calles a tamaño real

- La calle de la meta y el arranque de las cinco salidas van a escala 1:1; el resto del mapa sigue reducido (`docs/mapa.md`).
- **Planta y alturas:** Catastro, servicio INSPIRE de partes de edificio, consultado el 31/12/2026: unos 4.200 edificios a menos de 170 a 330 m de cada punto.
- **Fachadas:** `js/frentes.js`. Una ficha por casa en Pizarro y Gañanes, y una por tipo de casa o bloque en las cuatro calles de Sevilla: color, zócalo, huecos, rejas, balcones, remate y tejado.
- **Referencia:** vista a pie de calle de Google (imágenes de 2024 y 2026). Solo se ha mirado: el dibujo es propio, sin copiar fotos. **Sin números de portal ni nada que señale una casa.**

## Cómo funciona

- `EJES`: por calle, su punto de origen, dirección, y a cada lado una lista de frentes `[desde, hasta, ficha]` en metros.
- `reparte()` proyecta cada pared del Catastro sobre la calle y le pone el trozo de ficha que le toca. Si hay ficha pero no edificio (tapias, patios), levanta el muro.
- `pinta()` dibuja las fichas al cargar, en un lienzo de 2.048 px de ancho y 4.096 de alto como mucho en el móvil; si no caben, las reduce todas por igual.
- `geometria()` saca con volumen rejas, balcones, zócalos, cornisas, recercados, toldos y escalones.
- El resto de casas de una y dos plantas de Nerva y de los alrededores de calle Gañanes usan un surtido de 22 fichas (`SURT`), con rejas y balcones pintados.
- **Añadir una calle:** una entrada en `EJES`. Para ver los edificios y sus metros, proyectar `datos/mapa.json` sobre el eje.

## Alrededor de las casas

- **Azoteas y tejados** (`reparteReal` en `js/mundo.js`): antena en dos de cada tres casas, chimenea, depósito, placa solar, parabólica y máquinas de aire. Se reparten al azar, siempre igual, a 175 m de las salidas y 330 de la meta; en calidad baja, a 90 y 150.
- **Aparcamiento:** `plazas` en `EJES` pone asfalto con raya bajo cada coche: `aparca`, azul; `aparcab`, blanca. `pint` pone bordillo amarillo.
- **Nerva:** hormigón en todas las calles a menos de 330 m de la meta, porque así se ve en Augusto, Pizarro y la plaza. Antes solo en Pizarro, y en los cruces se montaban dos colores. Postes con cable y barandilla de tubo en las calles en cuesta.

## Comprobado y aproximado

- **Comprobado:** anchura de las casas, alturas, patios y manzanas (Catastro); orden, colores, zócalos y huecos de Pizarro entre −62 y 46 m, y de Gañanes entre −20 y 25 m (a la vista). Aspecto general de Pez Martillo, Canal, Julio César y San Juan de la Salle.
- **Aproximado:** medidas de los huecos, tramos más alejados, reparto exacto de comercios en Sevilla, posición de naranjos y coches aparcados, y anchura de las calzadas, algo mayor que la real para que quepan los coches.

## Dónde empieza cada salida

- Salvador dio las direcciones el 31/12/2026. Las salidas de Gañanes, Pez Martillo y Canal estaban a 150, 400 y 200 m; se movieron con `fuente/mueve_salida.py` y, en Pez Martillo, añadiendo antes sus calles con `fuente/une_salida.py`.
- El punto es el tramo de calle, no una casa. **Quién sale de dónde y los números no se escriben en ningún sitio.**
- **Entrada en Nerva:** Francisco López Real, Pelambre, Santa Ana, La Higuerita y Augusto llevan tapias de mampostería, olivos y postes donde no hay casas, como se ve en la calle. No está hecha casa por casa.
