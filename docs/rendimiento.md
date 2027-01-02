# Rendimiento

- El mundo se carga por parcelas de 128 m, y cada una por pasos (suelo, asfalto en dos mitades, casas, árboles) con unos 3,5 ms por fotograma.
- Las figuras repetidas se dibujan de una vez por tipo.
- Todo se dibuja una vez antes de empezar, para que nada se prepare a mitad de carrera.
- **Calidad automática:** seis escalones de nitidez y distancia (`ESCALON`). En la pantalla de carga se mide lo que tarda el móvil y se elige; en carrera, si la imagen media pasa de 19,5 ms, baja uno. Si bajar no mejora nada, el límite es del móvil (ahorro de batería) y vuelve al que tenía. Se recuerda para la próxima.
- Lo que no se mueve no recalcula su matriz.
- En pantallas táctiles, los árboles no hacen sombra.
- La pantalla no se apaga durante la carrera, si el navegador lo admite.
- Medido sin tarjeta gráfica, en un ordenador: simulación, 0,2 a 0,5 ms por fotograma; carga del mundo, 0,4 ms o menos en el 95 % y 19 ms en el peor paso, entrando en Nerva. **Falta medir en móviles de verdad.**
- Medido el 31/12/2026 en la página publicada, con la tarjeta gráfica de un portátil: los últimos 1,9 km de juego hasta la meta, entrada en Nerva incluida, mediana de 12 a 18 ms y máximo de 28 ms. No se prepara ningún material nuevo por el camino (31 programas antes y después). Antes del calentamiento previo había parones de 566 ms al entrar en Nerva.
- Memoria, medida en una carrera entera: unos 40 MB de datos, 9 de geometría y 77 de texturas, sin crecer. Unos 400.000 triángulos por fotograma. Disco: unos 4 MB en la caché del navegador.
- Segunda versión, en la página publicada y el portátil de Salvador: 57 fotogramas por segundo de media en la salida, con algún tirón de hasta 85 ms antes de repartir la carga del horizonte y los árboles. **Falta repetir esa medida.** Midiendo cada dibujo: mediana de 15 a 25 ms, 99 % por debajo de 38 ms y sin materiales nuevos a mitad de carrera (41 programas, siempre los mismos).
- Tercera versión, sin tarjeta gráfica y con el procesador a una cuarta parte: 9 ms de juego y 13 de preparar el dibujo por imagen, mediana. De 450.000 a 650.000 triángulos y de 135 a 310 dibujos por imagen; 23 MB de geometría y 71 de memoria de datos. 
- Tercera versión publicada, en un portátil con gráfica integrada Intel UHD: 60 imágenes por segundo, mediana de 16,7 ms, 99 % por debajo de 26,4 y máximo de 40, en 1.844 imágenes. La calidad automática eligió el escalón más bajo. **Falta medir en móviles: en la segunda versión, Salvador vio tirones.**
- Cuarta versión, sin tarjeta gráfica y con el procesador a una cuarta parte, comparada con la tercera en las mismas condiciones: 10 a 14 ms de juego y 19 a 23 de preparar el dibujo por imagen, casi igual. Con la calidad alta, entre un 1 % (Nerva) y un 48 % (Julio César) más de triángulos por los edificios del Catastro. Los edificios de cada parcela se levantan en tres pasos y las fachadas en cuatro, para no dar tirones. **Falta medir en móviles.**
- Lienzo de fachadas: 2.048 × 4.096 puntos como mucho en el móvil, unos 43 MB de memoria gráfica.
- Calidad: automática, alta, media (nitidez 1,35 y distancia 0,9) o baja.
- **Versiones 35 y 36 (2/1/2027), medidas en el portátil de Salvador (Intel UHD, a 1.229 × 476) en la salida de Pez Martillo:** la 34 había bajado a 35 imágenes por segundo en el escalón más bajo. Con la 35, 57 en automático y en «Baja», 54 en «Media», 45 en «Alta» y 32 en «Ultra» (antes, 32, 24, 20 y 17). La 36, igual con la mitad de triángulos (0,72 millones): 57, 57, 55, 45 y 34. En la 37 la calidad automática apunta más alto en ordenador (de 9,5 a 12,5 ms por imagen), porque «Media» ya iba a 55 y ella se quedaba en la mitad de nitidez. **La 37 y los móviles, sin medir.** Qué se encontró, por orden de peso:
  1. **Vértices repetidos.** Casi toda la geometría iba sin índice: cada triángulo llevaba sus tres puntos aunque los compartiera. `une()`, en `js/vista.js`, los junta al cargar. Solo con eso, de 28,4 a 14,6 ms por imagen.
  2. **Piezas a la espalda.** Árboles, coches, rejas y farolas se dibujaban en todo el círculo, y otra vez para la sombra. `antes()` deja solo las que ve la cámara y, para la sombra, las que caen en ella. El juego sigue escribiendo en `instanceMatrix` y `count` como siempre.
  3. **El suelo.** Leía siempre todas sus texturas, con filtro de 8. Ahora, solo las que pesan en cada punto, con filtro de 4 (2 en el móvil), y se dibuja el último.
  4. **Geometría fina solo de cerca** (`FINA`): los coches buenos, hasta 32 m en el móvil, 44 en automático, 70 en «Alta» y 120 en «Ultra». Por eso el móvil también los tiene.
  5. Las casas de los pueblos van por cuadrantes de 64 m, no por parcelas de 128.
- Triángulos por imagen: salida de Nerva, de 2,07 a 0,67 millones; en el móvil, de 0,4 a 0,9 en los pueblos (antes, de 1,1 a 1,4).
- **El móvil ya tiene sombra de árboles y coches aparcados**, de «Media» para arriba y del tercer escalón en adelante: con el recorte cuesta poco.
- **Para ver qué pesa:** `(await import('/js/vista.js')).pesa()` en la consola. `estado` dice cuántas piezas hay y cuántas se dibujan.
