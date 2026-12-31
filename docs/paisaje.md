# Paisaje y entorno

- `js/paisaje.js`: hojas de los árboles, campos, hierba, vallas. `js/lugares.js`: iglesias, Venta del Alto, puente, meta, aparcados y vecinos. `js/mundo.js`: lo coloca por parcelas.
- **Árboles:** tarjetas de hojas con transparencia. A menos de 147 m, el modelo completo; más lejos, uno unas quince veces más ligero (`LEJOS`).
- **Suelo:** el detalle se calcula en la tarjeta gráfica: cinco cultivos, arrozal con agua que refleja, dehesa y mina con estratos. El reparto de cultivos (`cultivo()`) es el mismo en el dibujo y en lo que se planta.
- **Relieve:** `alto()` suma lomas cerca y montes lejos, y bancales en la mina. Cerca de la carretera no se toca, para no estropear la conducción.
- **Tiempo:** `clima()` da también niebla de madrugada y relámpagos, iguales en todos los móviles. Los charcos salen de un ruido en el asfalto.
- **Sonido:** grillos, chicharras, ranas, pájaros, campanas a menos de 420 m de una iglesia, eco entre casas y truenos. Todo generado, sin archivos.
- El puente, las iglesias, la Venta y los cortijos son interpretaciones, no copias exactas.
