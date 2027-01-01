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
- La Puebla ampliada, en un portátil con Intel UHD: la versión 22 iba a 46 imágenes por segundo de media en la calle Larga y a 60 en la carretera de la Venta. La tarjeta tardaba 18,6 ms por imagen con 1,7 a 2 millones de triángulos. En la 23 se baja a 1,2 a 1,6 millones: coches y árboles de detalle solo en las parcelas pegadas (`CERCA`), sin sombra en antenas ni barandillas, y talanqueras y público por celdas (`celdas`, `veCorte`), que antes se dibujaban las de todo el circuito. Medido en el mismo portátil y sitio: 56 y 54 imágenes por segundo (antes 46 y 47), 14,6 ms de tarjeta y 1,1 millones de triángulos. En móviles no se ha medido.
